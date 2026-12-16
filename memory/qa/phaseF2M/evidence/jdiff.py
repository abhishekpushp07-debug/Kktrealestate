"""Recursive JSON diff: python jdiff.py A.json B.json → one line per differing path."""

import json
import sys


def walk(a, b, p, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            walk(a.get(k, "<absent>"), b.get(k, "<absent>"), f"{p}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{p}[{i}]", out)
    elif a != b:
        out.append(f"{p}: {json.dumps(a)[:120]} -> {json.dumps(b)[:120]}")


out: list = []
walk(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), "$", out)
print("\n".join(out) or "IDENTICAL")
print(f"{len(out)} differing paths", file=sys.stderr)
