"""R12b-K Q-1685: per arm, p95 change 12.0.2 -> X minus the control's change (12.0.2 -> 12.0.2), from r3_speed_ab logs."""
import re
import sys

O = "/root/r12bk/g2"
RX = re.compile(r"^(.+?)\s+n \d+/\d+\s+p50 ([\d.]+) → ([\d.]+) \(([+-][\d.]+)%\)\s+p95 ([\d.]+) → ([\d.]+) \(([+-][\d.]+)%\)\s+errors (\d+)/(\d+)")


def load(n):
    out = {}
    for ln in open(f"{O}/{n}.log"):
        m = RX.match(ln.strip())
        if m:
            out[m.group(1).strip()] = (float(m.group(4)), float(m.group(7)), int(m.group(8)) + int(m.group(9)))
    return out


ctl = load(sys.argv[-1] if sys.argv[-1].endswith("c") else "sc")
print("control (12.0.2 vs 12.0.2) p95 %:", {k: v[1] for k, v in ctl.items()})
worst = []
for n in sys.argv[1:]:
    r = load(n)
    rel = {k: round(r[k][1] - ctl[k][1], 1) for k in r}
    errs = sum(v[2] for v in r.values())
    worst.append(max(rel.values()))
    print(n, "p95 minus control (points):", rel, "| errors", errs)
print("max over trials:", worst)
