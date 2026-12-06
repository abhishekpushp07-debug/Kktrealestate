"""FIN-4 GST Register: what GST did we bill and collect? Account documents only, for every user (REQ-763). Each
invoice is the receipt's own invoice lines (services.elite.payment_docs.invoice_lines — the PDF invoice and the tie-out
read the same lines)."""

from collections import defaultdict

from db import db
from reports_powerful import base as B
from services import clock
from services import definitions as D
from services.elite.payment_docs import invoice_lines

DEFS = [
    ("Invoice", "The GST tax invoice issued with an Account receipt (series KKT/INV)."),
    ("Taxable value", "Receipt amount without GST; an advance is split as inclusive of GST at the booking's rate."),
    ("CGST / SGST", "GST is split in two halves (CGST rounded to the rupee, SGST the rest)."),
    ("Series check", "Every gap in the invoice series, with the recorded reason if one was registered."),
]


def period(f: dict) -> tuple[str, str]:
    t = f.get("to_date") or f.get("as_of") or clock.today().isoformat()
    y, m = int(t[:4]), int(t[5:7])
    return f.get("from_date") or f"{y if m >= 4 else y - 1}-04-01", t


async def build(user: dict, f: dict) -> dict:
    cid = user["company_id"]
    fr, t = period(f)
    lk = await B.lookups(cid)
    nums = await db.doc_numbers.find({"company_id": cid, "series": "invoice"}, {"_id": 0}).to_list(None)
    pays = {p["id"]: p async for p in db.payments.find({"id": {"$in": [n["payment_id"] for n in nums]}}, {"_id": 0})}
    bks = {
        b["id"]: b
        async for b in db.bookings.find(
            {"id": {"$in": list({p["booking_id"] for p in pays.values()})}},
            {"_id": 0, "id": 1, "pricing.agreement_gst_percent": 1, "flat_snapshot.flat_number": 1},
        )
    }
    rows = []
    for n in nums:
        p = pays.get(n["payment_id"])
        if not p or n.get("voided"):
            continue
        day = D.received_on(p) or p["payment_date"]
        if not fr <= day <= t:
            continue
        if f.get("projects") and p.get("project_id") not in f["projects"]:
            continue
        if f.get("towers") and p.get("block_id") not in f["towers"]:
            continue
        b = bks.get(p["booking_id"]) or {}
        rate = float((b.get("pricing") or {}).get("agreement_gst_percent") or 0)
        rate = int(rate) if rate.is_integer() else rate
        L = invoice_lines(p, rate)
        adv = L["advance"] or {}
        taxable = sum(r["taxable"] for r in L["rows"]) + (adv.get("taxable") or 0)
        cgst, sgst = sum(r["cgst"] for r in L["rows"]), sum(r["sgst"] for r in L["rows"])
        adv_gst = adv.get("gst") or 0
        rows.append(
            {
                "number": n["number"],
                "day": day,
                "month": day[:7],
                "customer": p.get("customer_name"),
                "flat": (b.get("flat_snapshot") or {}).get("flat_number"),
                "project": lk["projects"].get(p.get("project_id"), {}).get("name", "—"),
                "receipt": p.get("receipt_number"),
                "rate": rate,
                "taxable": taxable,
                "cgst": cgst + adv_gst - adv_gst // 2,
                "sgst": sgst + adv_gst // 2,
                "igst": 0,
                "gst": cgst + sgst + adv_gst,
                "total": p["amount_paise"],
                "booking_id": p["booking_id"],
                "k_month": day[:7],
                "k_rate": str(rate),
                "_sort": p["amount_paise"],
                "_d": {
                    "title": f"{n['number']} · {p.get('customer_name') or '—'}",
                    "sub": f"{day} · {p.get('receipt_number')} · GST {rate:g} %",
                    "link": f"/bookings/{p['booking_id']}",
                    "figs": [["GST", cgst + sgst + adv_gst, ""], ["Total", p["amount_paise"], "pos"]],
                },
            }
        )
    rows.sort(key=lambda r: r["number"])
    keys = ("taxable", "cgst", "sgst", "igst", "gst", "total")
    tot = {k: sum(r[k] for r in rows) for k in keys} | {"invoices": len(rows)}
    rates = defaultdict(lambda: dict.fromkeys(keys, 0) | {"n": 0})
    months = defaultdict(lambda: defaultdict(int))
    for r in rows:
        x = rates[r["rate"]]
        x["n"] += 1
        for k in keys:
            x[k] += r[k]
        months[r["month"]][f"{r['rate']:g}"] += r["gst"]
    gaps = await series_check(cid, nums)
    ties = [
        {"check": "Σ invoice GST = Total GST", "a": sum(r["gst"] for r in rows), "b": tot["gst"]},
        {"check": "CGST + SGST + IGST = GST", "a": tot["cgst"] + tot["sgst"] + tot["igst"], "b": tot["gst"]},
        {
            "check": "Taxable + GST = Total, every invoice",
            "a": sum(r["taxable"] + r["gst"] != r["total"] for r in rows),
            "b": 0,
        },
        {"check": "Σ rates = Total GST", "a": sum(x["gst"] for x in rates.values()), "b": tot["gst"]},
    ]
    for x in ties:
        x["ok"] = x["a"] == x["b"]
    return {
        "code": "FIN-4",
        "name": "GST Register",
        "question": "What GST did we bill and collect?",
        "account_only": True,
        "as_of": t,
        "from_date": fr,
        "to_date": t,
        "totals": tot | {"gaps": len(gaps)},
        "invoices": rows,
        "rates": [{"rate": k, **v} for k, v in sorted(rates.items())],
        "months": [{"month": m, **dict(v)} for m, v in sorted(months.items())],
        "gaps": gaps,
        "ties": ties,
        "ties_ok": all(x["ok"] for x in ties),
        "insights": insights(tot, rates, gaps),
        "definitions": [{"term": a, "text": b} for a, b in DEFS],
        "items": rows,
    }


async def series_check(cid: str, nums: list[dict]) -> list[dict]:
    skips = {s["number"]: s async for s in db.number_skips.find({"company_id": cid}, {"_id": 0})}
    by_fy = defaultdict(dict)
    for n in nums:
        by_fy[n.get("fy")][n["seq"]] = n
    out = []
    for fy, seqs in sorted(by_fy.items()):
        prefix = next(iter(seqs.values()))["number"].rsplit("/", 1)[0]
        for s in range(1, max(seqs) + 1):
            n = seqs.get(s)
            num = n["number"] if n else f"{prefix}/{s:05d}"
            if not n or n.get("voided"):
                why = (n or {}).get("void_reason") or (skips.get(num) or {}).get("reason")
                out.append(
                    {"number": num, "fy": fy, "kind": "Voided" if n else "Gap", "reason": why or "No reason recorded"}
                )
    return out


def insights(tot: dict, rates: dict, gaps: list) -> list[str]:
    from reports_powerful.fin1 import _cr

    if not tot["invoices"]:
        return ["No invoices in this period."]
    out = [f"{tot['invoices']} invoices carry {_cr(tot['gst'])} GST on {_cr(tot['taxable'])} taxable value."]
    for r, x in sorted(rates.items()):
        out.append(f"At {r:g} %: {x['n']} invoices, {_cr(x['gst'])} GST.")
    out.append(
        f"The invoice series has {len(gaps)} gaps or voided numbers." if gaps else "The invoice series has no gaps."
    )
    return out
