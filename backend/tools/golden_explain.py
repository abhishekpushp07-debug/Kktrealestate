"""3O: golden diff by field with rows matched by id (not position), so re-sorts drop out. Usage: golden_explain.py"""

import collections
import gzip
import json
import re
import sys

KEYS = ("booking_id", "id", "booking_number", "demand_id", "customer_id", "flat_id", "flat_number", "seq", "label")


def _key(r):
    for k in KEYS:
        if isinstance(r, dict) and k in r:
            return (k, json.dumps(r[k]))
    return None


COMBOS = (
    ("booking_number", "installment", "due_date"),
    ("booking_number", "installment"),
    ("milestone", "project_name", "plan"),
    ("milestone", "project"),
    ("milestone",),
    ("block_id",),
    ("block_name", "project_name"),
    ("block_name", "project"),
    ("booking_number",),
    ("name",),
    ("flat",),
)


def _combo(a, b):
    if not (a and b and all(isinstance(r, dict) for r in a + b)):
        return None
    for ck in COMBOS:
        if all(k in r for r in a + b for k in ck):
            ka = [tuple(json.dumps(r[k]) for k in ck) for r in a]
            kb = [tuple(json.dumps(r[k]) for k in ck) for r in b]
            if len(set(ka)) == len(ka) and len(set(kb)) == len(kb):
                return ck
    return None


def walk(a, b, path, out, samples):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            p = f"{path}.{k}"
            if k not in b:
                out[(re.sub(r"\[[^\]]*\]", "[]", p), "removed")] += 1
            elif k not in a:
                out[(re.sub(r"\[[^\]]*\]", "[]", p), "added")] += 1
            else:
                walk(a[k], b[k], p, out, samples)
    elif isinstance(a, list) and isinstance(b, list):
        ka = [_key(r) for r in a]
        if a and all(ka) and len(set(ka)) == len(ka):
            mb = {_key(r): r for r in b}
            for r, k in zip(a, ka):
                if k in mb:
                    walk(r, mb[k], f"{path}[{k[1]}]", out, samples)
                else:
                    out[(re.sub(r"\[[^\]]*\]", "[]", path) + "[]", "row gone")] += 1
            for k in set(mb) - set(ka):
                out[(re.sub(r"\[[^\]]*\]", "[]", path) + "[]", "row new")] += 1
        elif sorted(json.dumps(x, sort_keys=True) for x in a) == sorted(json.dumps(y, sort_keys=True) for y in b):
            if a != b:
                out[(re.sub(r"\[[^\]]*\]", "[]", path), "order-only")] += 1
        elif (ck := _combo(a, b)) is not None:
            ma, mb = (
                {tuple(json.dumps(r.get(k)) for k in ck): r for r in a},
                {tuple(json.dumps(r.get(k)) for k in ck): r for r in b},
            )
            for k in ma.keys() & mb.keys():
                walk(ma[k], mb[k], f"{path}[{'|'.join(k)}]", out, samples)
            for kind, ks in (("row gone", ma.keys() - mb.keys()), ("row new", mb.keys() - ma.keys())):
                if ks:
                    g = (re.sub(r"\[[^\]]*\]", "[]", path) + f"[] by {ck}", kind)
                    out[g] += len(ks)
                    samples[g].extend(sorted(" | ".join(k) for k in ks)[:2])
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{path}[{i}]", out, samples)
            if len(a) != len(b):
                out[(re.sub(r"\[[^\]]*\]", "[]", path), f"len {len(a)}->{len(b)}")] += 1
    elif a != b:
        g = (re.sub(r"\[[^\]]*\]", "[]", path), "changed")
        out[g] += 1
        if len(samples[g]) < 2:
            samples[g].append(f"{path}: {a} -> {b}")


base = json.load(gzip.open(sys.argv[1] if len(sys.argv) > 1 else "/root/kkt_golden/base.json.gz"))
new = json.load(gzip.open(sys.argv[2] if len(sys.argv) > 2 else "/root/kkt_golden/new.json.gz"))
for name in base:
    out, samples = collections.Counter(), collections.defaultdict(list)
    walk(base[name], new.get(name), "", out, samples)
    for (p, kind), c in sorted(out.items()):
        print(f"{name} | {p} | {kind} | {c}")
        for s in samples.get((p, kind), []):
            print(f"    e.g. {s[:230]}")
