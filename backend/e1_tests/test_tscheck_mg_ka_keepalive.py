"""MG / KA: one kept-alive connection to the running preview backend survives a ~6 s request; plus the repo's own KA test."""
import json, socket, subprocess, sys, time

HOST, PORT = "127.0.0.1", 8001


def _read_response(s):
    buf = b""
    while b"\r\n\r\n" not in buf:
        ch = s.recv(65536)
        assert ch, "connection closed while reading headers"
        buf += ch
    head, rest = buf.split(b"\r\n\r\n", 1)
    lines = head.decode().split("\r\n")
    status = int(lines[0].split()[1])
    hdr = {l.split(":", 1)[0].lower(): l.split(":", 1)[1].strip() for l in lines[1:]}
    n = int(hdr.get("content-length", 0))
    while len(rest) < n:
        ch = s.recv(65536)
        assert ch, "connection closed while reading body"
        rest += ch
    return status, hdr, rest[:n]


def test_keepalive_quick_then_slow_request_on_preview_backend():
    s = socket.create_connection((HOST, PORT), timeout=30)
    s.sendall(b"GET /api/health HTTP/1.1\r\nHost: localhost\r\nConnection: keep-alive\r\n\r\n")
    st1, h1, b1 = _read_response(s)
    print("quick", st1, b1[:80])
    assert st1 == 200
    body = json.dumps({"email": "admin@kkt.in", "password": "Kkt@12345"}).encode()
    s.sendall(b"POST /api/auth/login HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\n"
              b"Connection: keep-alive\r\nContent-Length: " + str(len(body)).encode() + b"\r\n\r\n")
    t0 = time.time()
    step = max(1, len(body) // 12)
    for i in range(0, len(body), step):  # dribble the body so the request lasts ~6 s
        s.sendall(body[i:i + step])
        time.sleep(0.5)
    st2, h2, b2 = _read_response(s)
    took = time.time() - t0
    print("slow", st2, round(took, 2), "s")
    assert took >= 5.5
    assert st2 == 200, b2[:200]
    s.close()


def test_repo_ka_keepalive_suite():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-n0", "tests/test_ka_keepalive.py"],
                       cwd="/app/backend", capture_output=True, text=True, timeout=240)
    print(r.stdout[-600:])
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-500:]
