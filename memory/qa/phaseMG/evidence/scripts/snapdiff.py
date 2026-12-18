"""MG: diff two snap.js snapshots. python3 snapdiff.py A.json B.json -> prints every collection/index/counter/permission/role change."""

import json
import sys

a, b = (json.load(open(p)) for p in sys.argv[1:3])
lines = []
for c in sorted(set(a["colls"]) | set(b["colls"])):
    x, y = a["colls"].get(c), b["colls"].get(c)
    if x is None:
        lines.append(f"NEW collection {c}: count {y['count']}, indexes {len(y['indexes'])}: " + "; ".join(y["indexes"]))
        continue
    if y is None:
        lines.append(f"GONE collection {c}")
        continue
    if x["count"] != y["count"]:
        lines.append(f"count {c}: {x['count']} -> {y['count']} ({y['count'] - x['count']:+d})")
    for i in sorted(set(y["indexes"]) - set(x["indexes"])):
        lines.append(f"index + {c}: {i}")
    for i in sorted(set(x["indexes"]) - set(y["indexes"])):
        lines.append(f"index - {c}: {i}")
ca, cb = set(a["counters"]), set(b["counters"])
for d in sorted(cb - ca):
    lines.append(f"counter now {d}")
for d in sorted(ca - cb):
    lines.append(f"counter was {d}")
for p in sorted(set(b["permission_codes"]) - set(a["permission_codes"])):
    lines.append(f"permission + {p}")
for p in sorted(set(a["permission_codes"]) - set(b["permission_codes"])):
    lines.append(f"permission - {p}")
ra, rb = ({r["k"]: set(r["p"]) for r in s["roles"]} for s in (a, b))
for k in sorted(set(ra) | set(rb)):
    if ra.get(k) != rb.get(k):
        lines.append(f"role {k}: + {sorted((rb.get(k) or set()) - (ra.get(k) or set()))} - {sorted((ra.get(k) or set()) - (rb.get(k) or set()))}")
print(f"# {a['at']} -> {b['at']} ({len(a['colls'])} -> {len(b['colls'])} collections)")
print("\n".join(lines) if lines else "NO CHANGES")
