"""3I parity: collected test ids vs the outcome of every id in the final standalone and replica-set chunk runs."""

import glob
import re
import sys
from collections import Counter

Q = "/app/memory/qa/phase3i"
R, TREES = {}, {}
for m in ("sa", "rs"):
    d, t = {}, Counter()
    for f in sorted(glob.glob(f"{Q}/chunks2_{m}/c*.log")):
        txt = open(f).read()
        tree = txt.split("\n", 1)[0].split()[1]
        for st, i in re.findall(
            r"\] (PASSED|SKIPPED|FAILED|ERROR) (tests/\S.*?)\s*$", txt, re.M
        ):
            d[i] = st
            t[tree] += 1
    R[m], TREES[m] = d, t
col = {
    m: {
        ln.strip()
        for ln in open(f"{Q}/collected_{m}.txt")
        if ln.startswith("tests/") and "::" in ln
    }
    for m in ("sa", "rs")
}
out = []
for m, name in (("sa", "standalone"), ("rs", "replica set (KKT_TXN_STRICT=1)")):
    d = R[m]
    c = Counter(d.values())
    out.append(
        f"{name}: collected {len(col[m])} · ran {len(d)} · passed {c['PASSED']} · skipped {c['SKIPPED']} · "
        f"failed {c['FAILED'] + c['ERROR']} · results by backend tree {dict(TREES[m])}"
    )
    out += [f"  collected but not run ({m}): {i}" for i in sorted(col[m] - set(d))]
    out += [f"  run but not collected ({m}): {i}" for i in sorted(set(d) - col[m])]
out.append(f"collected ids identical in both modes: {col['sa'] == col['rs']}")
a, b = R["sa"], R["rs"]
out += [
    f"outcome differs: {i}: standalone={a[i]} replica-set={b[i]}"
    for i in sorted(set(a) & set(b))
    if a[i] != b[i]
]
out += [
    f"skipped in both: {i}"
    for i in sorted(set(a) & set(b))
    if a[i] == b[i] == "SKIPPED"
]
out += [
    f"failed ({m}): {i}"
    for m, d in R.items()
    for i, v in sorted(d.items())
    if v in ("FAILED", "ERROR")
]
open(sys.argv[1] if len(sys.argv) > 1 else f"{Q}/parity_final.txt", "w").write(
    "\n".join(out) + "\n"
)
print("\n".join(out))
