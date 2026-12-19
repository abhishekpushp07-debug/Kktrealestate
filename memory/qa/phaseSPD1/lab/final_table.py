"""SPD1 final table: pooled p95 change (points) per screen per run; noise band = max |A/A| per screen over the clean A/As."""

import json
import statistics

RUNS = [("aa2", "A/A 12.2.2 (pre-started dumps)"), ("aa5", "A/A 12.2.3 (pre-started dumps)"),
        ("fx1", "12.0.2 vs fix (fix VERSION 12.2.2, no bump)"), ("fx8", "12.0.2 vs 12.2.3 (both pre-started)"),
        ("fx9", "12.0.2 vs 12.2.3 (both pre-started)"), ("fx5", "12.0.2 vs 12.2.3 (one-sided version-bump start)"),
        ("fx6", "12.0.2 vs 12.2.3 (one-sided version-bump start)"), ("aa6", "12.2.2 vs 12.2.3 (one-sided version-bump start)"),
        ("aa7", "A/A 12.2.3 pre-started vs 12.2.3 version-bump start")]  # fmt: skip
D = {}
for n, _ in RUNS:
    try:
        D[n] = json.load(open(f"/root/spd1/{n}/meter.json"))["screens"]
    except Exception:
        pass
S = list(next(iter(D.values())))
noise = {s: max(abs(D[a][s]["pooled_d95_pct"]) for a in ("aa2", "aa5") if a in D) for s in S}
print("| run | " + " | ".join(S) + " |")
print("|---|" + "---|" * len(S))
for n, label in RUNS:
    if n in D:
        print(f"| {n} {label} | " + " | ".join(f"{D[n][s]['pooled_d95_pct']:+.1f}" for s in S) + " |")
print("| noise band (max abs A/A) | " + " | ".join(f"±{noise[s]:.1f}" for s in S) + " |")
clean = [n for n in ("fx1", "fx8", "fx9") if n in D]
print("| clean runs: max − noise | " + " | ".join(f"{max(D[n][s]['pooled_d95_pct'] for n in clean) - noise[s]:+.1f}" for s in S) + " |")
print("| clean runs: mean | " + " | ".join(f"{statistics.mean(D[n][s]['pooled_d95_pct'] for n in clean):+.1f}" for s in S) + " |")
