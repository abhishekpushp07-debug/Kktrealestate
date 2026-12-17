"""Q-1671: after the real actions, what the app shows (its owner-app reads, which the screens print as they are) vs the
website's own reads, for ZZ App Test 4–7: status, flat, dues, ledger, demands, refund rows, waiver rows, numbers, and
History rows tagged via owner_app. Read-only."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402

ZZ = {"ZZ 4": "65e67e55-2486-4136-b4ba-4d987b0ca8fb", "ZZ 5": "ca638587-71f5-418e-8001-395935a4ca5d",
      "ZZ 6": "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2", "ZZ 7": "693ac3e7-becb-47aa-989b-6dc6572cf86f"}
SUM = ("due_paise", "account_due_paise", "cash_due_paise", "other_charges_due_paise", "paid_paise", "total_order_raised_paise")


def view(get, bid, app):
    pre = "/sales" if app else ""
    s, b, _ = get(f"{pre}/bookings/{bid}")
    s, lg, _ = get(f"{pre}/bookings/{bid}/ledger")
    s, rf, _ = get(f"{pre}/bookings/{bid}/refunds")
    s, wv, _ = get(f"{pre}/waivers?booking_id={bid}")
    rows = lg.get("rows", [])
    return {
        "status": b["status"], "flat_id": b["flat_id"], "flat": b["flat_snapshot"]["flat_number"], "version": b["version"],
        "summary": {k: (b.get("summary") or {}).get(k) for k in SUM},
        "demands": sorted((d["demand_number"], d.get("status"), d.get("total_demand")) for d in b.get("demands", [])),
        "ledger_rows": len(rows), "ledger_last": rows[-1] if rows else None,
        "refunds": sorted((r["refund_number"], r["status"], r.get("amount_total_paise")) for r in rf.get("items", [])),
        "waivers": sorted((w["waiver_number"], w["status"], w["amount_paise"], w.get("cn_number")) for w in wv.get("items", [])),
    }


def main():
    out, diffs = {}, 0
    for name, bid in ZZ.items():
        a = view(lambda p: kit.app("GET", p), bid, True)
        w = view(lambda p: kit.web("GET", p), bid, False)
        d = [k for k in a if json.dumps(a[k], sort_keys=True, default=str) != json.dumps(w[k], sort_keys=True, default=str)]
        s, h, _ = kit.web("GET", f"/audit-logs/entity/booking/{bid}")
        via = [(x["action"], x["created_at"][11:19]) for x in h["items"]
               if any(c.get("field") == "via" and c.get("new") == "owner_app" for c in x.get("changed_fields") or []) or (x.get("after") or {}).get("via") == "owner_app"]
        out[name] = {"app": a, "website": w, "differences": d, "history_via_owner_app": via}
        diffs += len(d)
        print(name, a["status"], a["flat"], a["flat_id"][:8], "due", a["summary"]["due_paise"], "refunds", a["refunds"], "waivers", len(a["waivers"]), "diff", d, "via", via)
    out["total_differences"] = diffs
    json.dump(out, open("/app/mobile/qa/aplc/q1671_app_vs_website.json", "w"), indent=1, default=str)
    print("total differences", diffs)


main()
