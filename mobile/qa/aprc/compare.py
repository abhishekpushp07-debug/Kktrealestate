"""AP-RC Q-1713 / Q-1714 summary from the scans.
  python3 compare.py → prints and writes qa/aprc/summary.json
Q-1714 twins: before (pre-pocket code) vs after, both 390 Light Normal. For every report/level and every card seen in
both, the title (row order) and every figure are compared; the totals tiles too; and "✓ Matches website" per view.
Q-1713: every squeeze finding in every after-scan (all combos).
"""
import glob
import json
import re

SUBROW = re.compile(r"(^|-)[a-z_.]+-\d+$")  # a nested sub-row card (its whole text), not a figure

OUT = "/app/mobile/qa/aprc"
b = json.load(open(f"{OUT}/scan_before_390_light_normal.json"))
a = json.load(open(f"{OUT}/scan_after_390_light_normal.json"))
tw = {"views": 0, "cards_compared": 0, "figures_compared": 0, "tiles_compared": 0, "diffs": [], "matches_website": {}}
for k, bv in b.items():
    av = a.get(k)
    if not av or "error" in av or "error" in bv:
        tw["diffs"].append([k, "missing/error", bool(av)])
        continue
    tw["views"] += 1
    tw["matches_website"][k] = av.get("matches")
    for rid, br in bv["rows"].items():
        ar = av["rows"].get(rid)
        if not ar:
            continue
        tw["cards_compared"] += 1
        if ar["title"] != br["title"]:
            tw["diffs"].append([k, rid, "title", br["title"], ar["title"]])
        for fk, fv in br["figs"].items():
            if SUBROW.search(fk) or "-seg-" in fk:
                continue
            tw["figures_compared"] += 1
            if ar["figs"].get(fk) != fv:
                tw["diffs"].append([k, rid, fk, fv, ar["figs"].get(fk)])
        extra = {x for x in set(ar["figs"]) - set(br["figs"]) if not SUBROW.search(x) and "-seg-" not in x}
        if extra:
            tw["diffs"].append([k, rid, "extra figures", sorted(extra)])
    for tk, tv in bv["totals"].items():
        tw["tiles_compared"] += 1
        if av["totals"].get(tk) != tv:
            tw["diffs"].append([k, tk, tv, av["totals"].get(tk)])
# HISTORY is the live activity log: the QA's own unlocks/views between the two scans add rows on top. Check that
# the before list is the after list shifted by those new rows (same titles and figures, same order).
def seq(v):
    rows = sorted(v["rows"].items(), key=lambda kv: int(kv[0].rsplit("-", 1)[1]))
    return [(r["title"], {k: x for k, x in r["figs"].items() if not SUBROW.search(k) and "-seg-" not in k}) for _, r in rows]
hist = {}
for k in [k for k in b if k.startswith("history/")]:
    sb, sa = seq(b[k]), seq(a.get(k, {"rows": {}}))
    off = next((o for o in range(0, 31) if sa[o:o + len(sb) - o] == sb[:len(sb) - o] and len(sb) - o >= 10), None)
    hist[k] = {"new_rows_on_top": off, "rows_matching_in_order": (len(sb) - off) if off is not None else 0}
# HISTORY's top 30 are the scans' own "viewed owner app link" events, so the two pages hold different events and
# cannot be paired; they are counted apart (the code path is the same as every other report's cards).
tw["history_live_rows_differing"] = len([x for x in tw["diffs"] if x[0].startswith("history/")])
tw["diffs"] = [x for x in tw["diffs"] if not x[0].startswith("history/")]
tw["history_shift"] = hist
sq = {}
for f in sorted(glob.glob(f"{OUT}/scan_after_*.json")):
    d = json.load(open(f))
    combo = f.split("scan_after_")[1][:-5]
    sq[combo] = {"views": len(d), "cards": sum(len(v.get("rows", {})) for v in d.values()),
                 "findings": sum(len(v.get("bad", [])) for v in d.values()), "overflow": sum(1 for v in d.values() if v.get("overflow")),
                 "errors": [k for k, v in d.items() if "error" in v], "examples": [x for v in d.values() for x in v.get("bad", [])][:5]}
out = {"q1714_twins": {**{k: v for k, v in tw.items() if k != "matches_website"},
                       "not_matching_website": {k: v for k, v in tw["matches_website"].items() if v and not v.startswith("✓")}},
       "q1713_squeeze": sq}
json.dump(out, open(f"{OUT}/summary.json", "w"), indent=1)
print(json.dumps(out, indent=1)[:5000])
