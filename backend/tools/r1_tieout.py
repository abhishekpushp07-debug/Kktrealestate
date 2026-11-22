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
    print(json.dumps({"db": dbname, "ok": ok, "failed": [x for x in out if not x["ok"]], "laws": len(out)}))
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    sys.exit(0 if asyncio.run(main(ap.parse_args().db)) else 1)
