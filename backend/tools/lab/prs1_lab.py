"""PRS1 lab (12.0.3) Q-1660 on one fresh copy (AFTER server): for every Available flat of the home company the owner-app
Present cost sheet equals the website wizard's numbers at list price — cost-ready: POST /api/flat-cost/{id}/price with
P5 0 (total before GST, GST, total final value); legacy: POST /api/bookings/breakdown-preview at the list price.
Q-1661 (P5 part): no P5 / cash key in any cost sheet, for Owner, Accounts without P5 and Sales."""

import argparse
import json
import uuid

from oa2_common import V1, Lab, wait


def keys_of(x) -> set:
    if isinstance(x, dict):
        return set(x) | set().union(*(keys_of(v) for v in x.values()))
    return set().union(*(keys_of(v) for v in x)) if isinstance(x, list) else set()


def call(L, *a):
    while True:
        st, js, r = L.call(*a)
        if not wait(r):  # 429: the owner-app read limit, wait its Retry-After
            return st, js, r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "accounts", "sales"))
    L.tick("accounts", drop=("reports.cash_vs_account.view",))
    keys = {w: L.link(w, f"dev-prs1-{w}-{uuid.uuid4().hex[:6]}") for w in ("owner", "accounts", "sales")}
    R = {"flats": 0, "ready": 0, "legacy": 0, "equal": 0, "differences": [], "p5_hits": [], "statuses": {}}
    for f in L.db.flats.find({"company_id": L.home, "status": "Available", "is_active": {"$ne": False}}, {"_id": 0}):
        R["flats"] += 1
        st, app, _ = call(L, "POST", f"{V1}/sales/flats/{f['id']}/present/cost-sheet", keys["owner"], {})
        R["statuses"][str(st)] = R["statuses"].get(str(st), 0) + 1
        if st != 200:
            R.setdefault("refused", []).append([f["flat_number"], st, app.get("code"), str(app.get("detail"))[:80]])
            continue
        if app["model"] == "3j-v2":
            R["ready"] += 1
            _, w, _ = L.call("POST", f"/api/flat-cost/{f['id']}/price", L.tok["owner"], {"p5": 0})
            web = [round(w[k] * 100) for k in ("total_before_gst", "total_gst", "total_deal_value")]
            got = [app["total_before_gst_paise"], app["total_gst_paise"], app["total_deal_value_paise"]]
        else:
            R["legacy"] += 1
            body = {"flat_id": f["id"], "agreement_value": f["price_paise"] / 100, "has_plan": app["plan"] is not None}
            _, w, _ = L.call("POST", "/api/bookings/breakdown-preview", L.tok["owner"], body)
            web = [w[k] for k in ("agreement_value_paise", "gst_total_paise", "total_final_value_paise")]
            got = [app[k] for k in ("agreement_value_paise", "gst_total_paise", "total_final_value_paise")]
        if web == got:
            R["equal"] += 1
        else:
            R["differences"].append([f["flat_number"], app["model"], web, got])
        for who, k in keys.items():
            s2, js, _ = call(L, "POST", f"{V1}/sales/flats/{f['id']}/present/cost-sheet", k, {})
            ks = {k.lower() for k in keys_of(js)} if s2 == 200 else set()
            if any("p5" in k or "cash" in k or k == "agreement_base" for k in ks):
                R["p5_hits"].append([who, f["flat_number"]])
    R["PASS"] = R["flats"] > 0 and R["equal"] == R["ready"] + R["legacy"] and not R["differences"] and not R["p5_hits"]
    json.dump(R, open(a.out, "w"), indent=1)
    print(json.dumps({k: R[k] for k in ("flats", "ready", "legacy", "equal", "PASS")}))


if __name__ == "__main__":
    main()
