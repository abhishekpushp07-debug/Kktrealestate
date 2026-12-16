"""Phase RC: every hub card's href (from the browser) equals the route its old button opened (old ReportsV3 rules)."""

import json
import sys

import requests

API, TOK, HUB, PW = sys.argv[1:5]
h = {"Authorization": f"Bearer {TOK}"}
d = requests.get(f"{API}/reports/v3", headers=h, timeout=120).json()
want = {"hub-universal-builder": "/reports/universal", "hub-powerful-financials": "/reports/powerful"}
for k in ["finance", "inventory", "project", "company", "customer"]:
    want[f"hub-universal-preset-{k}"] = f"/reports/universal?preset={k}"
for k in ["company-summary", "tower-complete", "dues-list", "method-analysis"]:
    want[f"hub-universal-{k}"] = f"/reports/universal?report={k}"
if d.get("one_click"):
    want["hub-one-click"] = f"/reports/v3/{d['one_click']}"
for t in [t for s in d["segments"] for t in s["tiles"]] + d["control_room"]:
    want[f"hub-tile-{t['key']}"] = (
        f"/reports/v3/{t['key']}" if t["live"] else f"/reports/{t['legacy']}" if t.get("legacy") else None
    )
meta = requests.get(f"{API}/powerful/meta", headers=h, timeout=120).json()
pw_want = {f"pw-hub-{r['code']}": f"/reports/powerful/{r['code']}" for s in meta["sections"] for r in s["reports"]}
got, pw_got = json.load(open(HUB)), json.load(open(PW))
bad = [(k, want.get(k), got.get(k)) for k in sorted(set(want) | set(got)) if want.get(k) != got.get(k)]
bad += [
    (k, pw_want.get(k), pw_got.get(k)) for k in sorted(set(pw_want) | set(pw_got)) if pw_want.get(k) != pw_got.get(k)
]
print(json.dumps({"hub_cards": len(got), "powerful_cards": len(pw_got), "mismatches": bad}))
