"""Classify every leaf difference between two FIN golden dumps (m28 vs c129) for the ORD2 record."""

import collections
import gzip
import json
import re
import sys

a, b = (json.load(gzip.open(p)) for p in sys.argv[1:3])
MONEY_SUMMARY = re.compile(r"(total|band|due|overdue|d90|gross|advance|amount|outstanding|count|n\b)", re.I)
diffs = []


def walk(x, y, path):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in set(x) | set(y):
            walk(x.get(k), y.get(k), f"{path}.{k}")
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (u, v) in enumerate(zip(x, y)):
            walk(u, v, f"{path}[{i}]")
    elif x != y:
        diffs.append((path, x, y))


for k in a:
    walk(a[k], b.get(k), k)
C = collections.Counter()
for p, x, y in diffs:
    rep = re.search(r"/(FIN-\d)/", p).group(1)
    shape = re.sub(r"\[\d+\]", "[]", p.split("/", 1)[1])
    shape = re.sub(r"^FIN-\d/\d+", "", shape)
    C[(rep, shape)] += 1
for (rep, s), n in sorted(C.items()):
    print(n, rep, s)
print("TOTAL", len(diffs), "reports", sorted({r for r, _ in C}))
