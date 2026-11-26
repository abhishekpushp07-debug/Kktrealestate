"""5S S2 Home A/B: pool the raw screen samples of the lab runs per arm and step → n, p50, p95, p99."""

import glob
import json
import re
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "/app/memory/qa/phase5s/s2"


def pct(v, p):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(p * len(v)))]) if v else None


arms = {}
for f in sorted(glob.glob(f"{D}/ab_*_*.json")):
    arm = re.search(r"ab_(\w+?)_\d\.json", f).group(1)
    for s in json.load(open(f)):
        for scr, raw in (s.get("screens_raw") or {}).items():
            arms.setdefault((s["users"], scr), {}).setdefault(arm, []).extend(raw)
print("| Users | Screen | arm | n | p50 | p95 | p99 |")
print("|---|---|---|---|---|---|---|")
for (u, scr), by in sorted(arms.items()):
    if scr not in ("home", "booking", "bookings", "customer", "customers", "dues"):
        continue
    for arm in ("pre", "off", "on"):
        if arm in by:
            v = by[arm]
            print(f"| {u} | {scr} | {arm} | {len(v)} | {pct(v, 0.5)} | {pct(v, 0.95)} | {pct(v, 0.99)} |")
