"""TRF1 FIN check: W (12.1.1) vs A (fix1212) FIN golden, with flat labels masked and every list compared as a multiset
(rows ordered by the flat label move when the label moves). Remaining differences = money or anything else."""
import gzip, json, re, sys
W, A = (json.load(gzip.open(f)) for f in sys.argv[1:3])
LBL = {"flat", "flat_number", "unit", "flat_label"}
def norm(x):
    if isinstance(x, dict):
        return {k: norm(v) for k, v in x.items() if k not in LBL}
    if isinstance(x, list):
        return sorted((norm(v) for v in x), key=lambda v: json.dumps(v, sort_keys=True))
    if isinstance(x, str):
        return re.sub(r"\b[A-Z]{1,2}-?\d{1,4}\b", "<flat>", x)
    return x
bad = [k for k in sorted(set(W) | set(A)) if norm(W.get(k)) != norm(A.get(k))]
print(json.dumps({"responses": len(W), "differ_after_masking": len(bad), "examples": bad[:8]}))
def walk(a, b, p, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            walk(a.get(k), b.get(k), p + "." + k, out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{p}[{i}]", out)
    elif a != b:
        out.append((p, str(a)[:90], str(b)[:90]))
if len(sys.argv) > 3:
    for k in bad[:: max(1, len(bad) // 12)]:
        o = []
        walk(norm(W[k]), norm(A[k]), k, o)
        print(len(o), o[:2])
