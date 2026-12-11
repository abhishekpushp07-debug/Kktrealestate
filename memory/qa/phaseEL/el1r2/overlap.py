"""Mimic xdist -n 2: worker W1 runs el3-style lock→unlock; worker W2 runs the el6 steps. Every request is logged."""
import sys, json, time, threading
sys.path.insert(0, "/app/backend/e1_tests")
import httpx
from _el import TS, LOCK, UNLOCK, BASE, staff, client
from conftest import _pw

log, lk = [], threading.Lock()


def rec(who, what, r):
    with lk:
        log.append({"t": round(time.time() % 1000, 2), "who": who, "req": what, "status": r.status_code,
                    "code": (r.json() or {}).get("code") if r.content else None})


def w1(n):
    for _ in range(n):
        rec("W1", "lock (no code, 6-digit)", staff("", "", LOCK)); time.sleep(1.5)
        rec("W1", "unlock (no code, 10-digit)", staff("", "", UNLOCK)); time.sleep(0.7)


def w2(n):
    for _ in range(n):
        r = staff(*TS); rec("W2", "TS7101 staff login (real PIN)", r)
        if r.status_code == 200:
            t = client(r.json()["access_token"])
            rec("W2", "TS7101 /auth/me", t.get("/auth/me"))
        for p in (LOCK, UNLOCK):
            rec("W2", f"TS7101 code + unknown phone + {len(p)}-digit EL code", staff("TS7101", "9876571999", p))
        r = httpx.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": _pw()}, timeout=60)
        rec("W2", "KKT admin@kkt.in email login (el6 last line)", r)


n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
a, b = threading.Thread(target=w1, args=(n,)), threading.Thread(target=w2, args=(n,))
a.start(); b.start(); a.join(); b.join()
end = staff("", "", UNLOCK)  # leave KKT unlocked no matter what
for row in sorted(log, key=lambda x: x["t"]):
    print(json.dumps(row))
bad = [r for r in log if r["who"] == "W2" and r["status"] == 409]
print("SUMMARY 409s seen by W2:", json.dumps(sorted({r["req"] for r in bad})), "final unlock:", end.status_code)
