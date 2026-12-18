"""oa2r1f: minimal proof of the dropped-call cause (uvicorn 0.25 keep-alive timer + a 'pipelined' next request).
A keep-alive client sends call 2 the moment it has read call 1's full body (Content-Length), i.e. before a BaseHTTPMiddleware
app has sent its final empty body message. uvicorn then queues call 2 as pipelined, arms the 5 s keep-alive timer when call 1
completes and never disarms it, so call 2 is cut off at 5 s if it takes longer. Usage: python ka_repro.py PORT (server: ka_app)."""

import socket
import sys
import time

port = int(sys.argv[1])
slow = sys.argv[2] if len(sys.argv) > 2 else "6"
FIRST = sys.argv[3] if len(sys.argv) > 3 else "fast"


def read_response(sock):
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(65536)
        if not chunk:
            return None, buf
        buf += chunk
    head, body = buf.split(b"\r\n\r\n", 1)
    n = int([h.split(b":")[1] for h in head.split(b"\r\n") if h.lower().startswith(b"content-length")][0])
    while len(body) < n:
        chunk = sock.recv(65536)
        if not chunk:
            return None, head + body
        body += chunk
    return head.split(b"\r\n")[0].decode(), body


s = socket.create_connection(("127.0.0.1", port))
s.sendall(("GET /" + FIRST + " HTTP/1.1\r\nHost: x\r\n\r\n").encode())
st1, _ = read_response(s)
s.sendall(f"GET /slow?s={slow} HTTP/1.1\r\nHost: x\r\n\r\n".encode())  # at once, on the same connection
t = time.perf_counter()
st2, raw = read_response(s)
ms = round((time.perf_counter() - t) * 1000)
print(f"call 1: {st1}; call 2 (/slow {slow} s): {st2 or 'DROPPED (connection closed without response)'} after {ms} ms")
