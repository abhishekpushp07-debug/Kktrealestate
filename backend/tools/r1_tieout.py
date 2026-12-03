"""R1 tie-out laws on any copy (preview / medium / volume), in-process (no server start-up tasks): book KPIs ↔
customer-status / outstanding / inventory-status, Regular + Family = All, Σ projects = company, no negative due.
Usage: python -m tools.r1_tieout --db kkt_volume"""

import argparse
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def main(dbname: str):
    os.environ["DB_NAME"] = dbname
    import httpx

    import server

    out, ok = [], True

    def law(name, a, b):
        nonlocal ok
        ok &= a == b
        out.append({"law": name, "book": a, "existing": b, "ok": a == b})

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=server.app), base_url=os.environ["R1_BASE"], timeout=600
    ) as c:
        tok = (
            await c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["TEST_PASSWORD"]})
        ).json()["access_token"]
        h = {"Authorization": f"Bearer {tok}"}
        run = (await c.post("/api/universal/run", json={"preset": "project"}, headers=h)).json()
        kpi = {k["key"]: k["value"] for k in run["sections"]["exec"]["kpis"]}
        cs = (await c.get("/api/reports/v3/customer-status", params={"page_size": 1}, headers=h)).json()["totals"]
        for k in (
            "total_deal_value",
            "total_agreement_value",
            "total_p5",
            "bills_raised",
            "cash_received",
            "total_due",
        ):
            law(f"book {k} = Customer status", kpi[k], cs[k])
        L = run["sections"]["customers"]["lines"]
        law(
            "book Account received = Customer status",
            L["All"]["account_self"] + L["All"]["home_loan"],
            cs["account_received"],
        )
        o = (await c.get("/api/reports/outstanding-v2", params={"group_by": "tower"}, headers=h)).json()["totals"]
        law("book due = Outstanding", L["All"]["total_due"], o["outstanding_paise"])
        law("book advance = Outstanding", L["All"]["advance_total"], o["advance_paise"])
        inv = (await c.get("/api/reports/v3/inventory-status", params={"page_size": 1}, headers=h)).json()["totals"]
        donut = {x["status"]: x["count"] for x in run["sections"]["inventory"]["donut"]}
        law("book flats = Inventory status", sum(donut.values()), inv["flats"])
        bs = inv["by_status"]
        law(
            "book booked+family = Inventory booked+sold",
            donut.get("Booked", 0) + donut.get("Family", 0),
            bs.get("Booked", 0) + bs.get("Sold", 0),
        )
        for k in ("total_due", "received", "bills_raised", "total_deal_value"):
            law(f"Regular + Family = All ({k})", L["Regular"][k] + L["Family"][k], L["All"][k])
        meta = (await c.get("/api/universal/meta", headers=h)).json()
        per = 0
        for p in meta["options"]["projects"]:
            r = (
                await c.post(
                    "/api/universal/run", json={"sections": ["exec"], "filters": {"projects": [p["id"]]}}, headers=h
                )
            ).json()
            per += next(k["value"] for k in r["sections"]["exec"]["kpis"] if k["key"] == "total_due")
        law("Σ projects due = company due", per, kpi["total_due"])
        rows = run["sections"]["customers"]["regular"] + run["sections"]["customers"]["family"]
        law("no negative due", min([r["total_due"] for r in rows] or [0]) >= 0, True)
        law("built-in ties all pass", all(t["ok"] for t in run["ties"]), True)
        ov = {
            x["group"]: x
            for x in (await c.get("/api/reports/outstanding-v2", params={"group_by": "booking"}, headers=h)).json()[
                "rows"
            ]
        }
        ob = {"band_0_30": "band_0-30", "band_31_60": "band_31-60", "band_61_90": "band_61-90", "band_90p": "band_90+"}
        bad = [r["booking_number"] for r in rows if any(r[u] != ov[r["booking_number"]][o] for u, o in ob.items())]
        law("ageing bands per booking = Outstanding bands (mismatches)", bad[:5], [])
        heat = sum(sum(v for k, v in x.items() if k != "tower") for x in run["sections"]["dues"]["heat"])
        law("Σ ageing bands = overdue", heat, kpi["overdue_amount"])
        law("Σ ageing bands = Outstanding overdue", heat, sum(ov[r["booking_number"]]["overdue_paise"] for r in rows))
        for k in run["sections"]["exec"]["kpis"]:
            if k["kind"] == "money":
                dr = (await c.post("/api/universal/drill", json={"kpi": k["key"]}, headers=h)).json()
                law(f"drill {k['key']} rows sum = card", dr["sum"], k["value"])
        # JRN-293: Σ methods (default period = current FY) = Collections for the same period
        pm = (await c.post("/api/universal/reports/method-analysis", json={"filters": {}}, headers=h)).json()
        cv = (
            await c.get(
                "/api/reports/collections-v2",
                params={"from_date": pm["period"]["from"], "to_date": pm["period"]["to"]},
                headers=h,
            )
        ).json()["totals"]
        law("Σ methods (FY) = Collections (same period)", pm["total"], cv["total_paise"])
        law("Σ project → month = Σ methods", sum(g["total"] for g in pm["groups"]), pm["total"])
        # company summary: Σ disbursement rows = project-loan disbursed total
        csr = (await c.post("/api/universal/reports/company-summary", json={"filters": {}}, headers=h)).json()
        ms = (await c.get("/api/project-loans/money/all-sources", headers=h)).json()
        law(
            "Σ disbursement rows = project loans disbursed",
            sum(d["amount"] for d in csr["disbursements"]),
            ms["project_loan_paise"],
        )
        tw = csr["towers"]
        cols = [k for k, v in tw["total"].items() if isinstance(v, int) and not isinstance(v, bool)]
        law("company summary Total row = Σ tower rows (every numeric column)",
            [k for k in cols if tw["total"][k] != sum(r.get(k) or 0 for r in tw["rows"])], [])  # fmt: skip
        hub = (await c.get("/api/universal/hub-figures", headers=h)).json()
        law("hub Whole-project tile = book Total deal value", hub["project"]["amount_paise"], kpi["total_deal_value"])
        law("hub Payment dues tile = dues list total", hub["dues-list"]["amount_paise"],
            (await c.post("/api/universal/reports/dues-list", json={"filters": {}}, headers=h)).json()["total"])  # fmt: skip
        # R1-V #7: the bridge between the two due definitions
        cst = (await c.get("/api/reports/v3/customer-status", params={"page_size": 1}, headers=h)).json()["totals"]
        oc = (await c.get("/api/reports/v3/other-charges", params={"page_size": 1}, headers=h)).json()["totals"]
        law(
            "instalment dues + other-charges balance = balance due incl. other charges",
            cst["account_dues"] + cst["cash_dues"] + oc["balance_paise"],
            cst["total_due"],
        )
    # R1-V #3: stage received never exceeds that booking's cleared receipts; received + waived = paid on the bills
    from db import db
    from reports_universal import engine as E

    admin = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    ds = await E.dataset(admin, {})
    det = await E.customer_detail(ds)
    rec = {}
    for p in ds["pays"]:
        rec[p["booking_id"]] = rec.get(p["booking_id"], 0) + p["amount_paise"]
    over = [b for b, d in det.items() if sum(s["received"] for s in d["stages"]) > rec.get(b, 0)]
    law("bookings whose stage received exceeds their receipts", over[:5], [])
    law(
        "Σ stage received + Σ stage waived = Σ paid on bills",
        sum(s["received"] + s["waived"] for d in det.values() for s in d["stages"]),
        sum(d["paid_total"] for d in det.values()),
    )
    print(json.dumps({"db": dbname, "ok": ok, "failed": [x for x in out if not x["ok"]], "laws": len(out)}))
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    from tools._env import bind_db

    name = bind_db(ap.parse_args().db)
    sys.exit(0 if asyncio.run(main(name)) else 1)
