#!/usr/bin/env python3
# GR2 Q-258: SHA-256 of the 135 stack files + lab edit + r1 evidence, new /root/oa2wt vs /root/old_wt2/oa2wt
import hashlib, os, sys
NEW, OLD = "/root/oa2wt", "/root/old_wt2/oa2wt"
files = [l.strip() for l in open("/app/memory/forkpack/stack_files.txt") if l.strip()]
extra = ["backend/tools/lab/oa2r1_lab.py"]
ev = []
for root in (NEW, OLD):
    for d, _, fs in os.walk(os.path.join(root, "memory/qa/phaseOA2/r1")):
        ev += [os.path.relpath(os.path.join(d, f), root) for f in fs]
paths = sorted(set(files + extra + ev))


def sha(p):
    if os.path.islink(p):
        return "link:" + os.readlink(p)
    if not os.path.exists(p):
        return "MISSING"
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


diff = 0
with open("/root/gr2/manifest.tsv", "w") as out:
    out.write("path\tnew\told\tsame\n")
    for p in paths:
        a, b = sha(os.path.join(NEW, p)), sha(os.path.join(OLD, p))
        same = a == b
        diff += not same
        out.write(f"{p}\t{a}\t{b}\t{'OK' if same else 'DIFF'}\n")
        if not same:
            print("DIFF", p, a[:12], b[:12])
n_ev = len(set(ev))
both_missing = sum(1 for p in paths if sha(os.path.join(NEW, p)) == "MISSING" == sha(os.path.join(OLD, p)))
print(f"stack files {len(files)}, lab edit {len(extra)}, evidence files {n_ev}, total paths {len(paths)}, "
      f"absent in both (stack deletions) {both_missing}, differences {diff}")
sys.exit(1 if diff else 0)
