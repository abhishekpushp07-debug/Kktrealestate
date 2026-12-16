import json
import os
import sys

D = "/app/memory/qa/phaseA1/lab/"
a, b = sys.argv[1], sys.argv[2]
if not os.path.exists(D + b):
    print("not yet")
    raise SystemExit
with open(D + a) as fa, open(D + b) as fb:
    A, B = json.load(fa), json.load(fb)
EXIST = ("home", "booking", "bookings", "customers", "customer", "dues")
for x, y in zip(A, B):
    print("users", x["users"], "cpu", x["cpu_avg"], "->", y["cpu_avg"], "errors", x["errors"], y["errors"])
    for k in sorted(set(x["screens"]) | set(y["screens"])):
        p = x["screens"].get(k, [0, 0, 0, 0])
        q = y["screens"].get(k, [0, 0, 0, 0])
        ch = f"{(q[2] - p[2]) / p[2] * 100:+.0f}%" if p[2] else "new"
        mark = " *" if k in EXIST else ""
        print(f"  {k:16} p95 {p[2]:>6} -> {q[2]:>6} {ch:>6}   p50 {p[1]}->{q[1]}   n {p[0]}->{q[0]}{mark}")
