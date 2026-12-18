"""PN1: staff PIN sign-in latency under 10 concurrent sign-ins, A/B (old tree vs PN1 tree on ONE lab copy), interleaved
A,B,A,B… rounds. Each round: 10 threads × N sign-ins (`POST /api/auth/staff/login`, the 5 lab people's real PINs,
spread over test IPs so no per-IP limit is hit). Reports p50/p95 per tree.
python tools/lab/pn1_signin.py --a URL --b URL --db DB --out F.json [--rounds 4] [--per 10]"""

import argparse
import json
import sys
import threading
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import BY, PIN, Lab, ip


def p(xs, q):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(q * len(xs)))], 1) if xs else None


def burst(L, per, out):
    who = list(L.phone)

    def one(i):
        s = requests.Session()
        for k in range(per):
            w = who[(i + k) % len(who)]
            t = time.perf_counter()
            r = s.post(L.B + "/api/auth/staff/login", json={"code": L.code, "phone": L.phone[w], "pin": PIN},
                       headers={**BY, **ip()}, timeout=120)  # fmt: skip
            out.append(((time.perf_counter() - t) * 1000, r.status_code))

    ts = [threading.Thread(target=one, args=(i,)) for i in range(10)]
    [t.start() for t in ts]
    [t.join() for t in ts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rounds", type=int, default=4)
    ap.add_argument("--per", type=int, default=10)
    a = ap.parse_args()
    labs = {"A": Lab(a.a, a.db), "B": Lab(a.b, a.db)}
    labs["A"].people()
    labs["B"].tok, labs["B"].phone, labs["B"].code = labs["A"].tok, labs["A"].phone, labs["A"].code
    res = {"A": [], "B": []}
    for _ in range(a.rounds):
        for k in ("A", "B"):
            burst(labs[k], a.per, res[k])
    R = {k: {"n": len(v), "p50_ms": p([x for x, _ in v], 0.5), "p95_ms": p([x for x, _ in v], 0.95),
             "statuses": sorted({s for _, s in v})} for k, v in res.items()}  # fmt: skip
    R["p95_change_pct"] = round((R["B"]["p95_ms"] - R["A"]["p95_ms"]) * 100 / R["A"]["p95_ms"], 1)
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps(R))
    return 0 if R["A"]["statuses"] == R["B"]["statuses"] == [200] else 1


if __name__ == "__main__":
    sys.exit(main())
