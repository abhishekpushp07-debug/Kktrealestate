"""R0-C (REQ-484…487, 490): the Elite tax invoice-cum-receipt and P5 receipt — one page each, generated on demand,
same bytes for the same data, never stored. Built on services.elite.style (the shared design system)."""

from reportlab.pdfbase import pdfmetrics

from crypto import decrypt_field, mask
from db import db
from reports_v3.three import of as three_of
from services import clock, doc_series
from services.elite.style import FONTS, MARGIN, PAGE_H, PAGE_W, TYPE, Page, rupees
from services.money import amount_in_words
from services.pdf import fmt_date, verify_code

SAC_DEFAULT = "995411"
STATES = {
    "10": "Bihar", "09": "Uttar Pradesh", "07": "Delhi", "19": "West Bengal", "20": "Jharkhand", "27": "Maharashtra",
    "29": "Karnataka", "33": "Tamil Nadu", "36": "Telangana", "24": "Gujarat", "08": "Rajasthan", "06": "Haryana",
}  # fmt: skip


def state_of(company: dict) -> str:
    return (
        company.get("state")
        or STATES.get((company.get("gstin") or "")[:2])
        or (company.get("address") or {}).get("state")
        or ""
    )


def split_gst(gst_paise: int) -> tuple[int, int]:
    """REQ-485: CGST = GST ÷ 2 rounded half-up to the rupee; SGST = the rest (so CGST + SGST = GST exactly)."""
    cgst = min(gst_paise, ((gst_paise + 100) // 200) * 100) if gst_paise % 100 == 0 else round(gst_paise / 2)
    return cgst, gst_paise - cgst


def invoice_lines(p: dict, gst_pct: float) -> dict:
    """Account allocations → taxable rows; the GST allocation is spread over them (largest remainder, whole paise);
    an advance part is split as inclusive of GST at the booking's account GST %."""
    allocs = p.get("allocations") or [
        {
            "kind": p.get("against"),
            "name": p.get("other_charge_name") or "Payment",
            "amount_paise": p["amount_paise"],
            "category": p.get("payment_category"),
        }
    ]
    gst_total = sum(
        a["amount_paise"] for a in allocs if a.get("kind") == "OTHER_CHARGE" and (a.get("name") or "").upper() == "GST"
    )
    taxable = [
        a
        for a in allocs
        if a.get("kind") != "ADVANCE"
        and not (a.get("kind") == "OTHER_CHARGE" and (a.get("name") or "").upper() == "GST")
    ]
    adv = sum(a["amount_paise"] for a in allocs if a.get("kind") == "ADVANCE")
    base = sum(a["amount_paise"] for a in taxable)
    rows, given = [], 0
    for i, a in enumerate(taxable):
        g = gst_total - given if i == len(taxable) - 1 else (gst_total * a["amount_paise"] // base if base else 0)
        given += g
        c, s = split_gst(g)
        rows.append(
            {
                "desc": a.get("name") or "Instalment",
                "due": a.get("due_date"),
                "taxable": a["amount_paise"],
                "cgst": c,
                "sgst": s,
            }
        )
    if not taxable and gst_total:
        c, s = split_gst(gst_total)
        rows.append({"desc": "GST on earlier bills", "due": None, "taxable": 0, "cgst": c, "sgst": s})
    advance = None
    if adv:
        adv_tax = round(adv * 100 / (100 + gst_pct)) if gst_pct else adv
        advance = {"amount": adv, "taxable": adv_tax, "gst": adv - adv_tax, "pct": gst_pct}
    return {"rows": rows, "advance": advance, "gst_total": gst_total}


async def gather(payment_id: str, company_id: str) -> dict | None:
    p = await db.payments.find_one({"id": payment_id, "company_id": company_id}, {"_id": 0})
    if not p:
        return None
    num = await doc_series.get(p["id"])
    if not num:
        return {"payment": p, "number": None}
    b = await db.bookings.find_one({"id": p["booking_id"]}, {"_id": 0}) or {}
    c = await db.customers.find_one({"id": p["customer_id"]}, {"_id": 0}) or {}
    co = await db.companies.find_one({"id": company_id}, {"_id": 0}) or {}
    pr = (
        await db.projects.find_one({"id": b.get("project_id")}, {"_id": 0, "name": 1, "address": 1, "rera_number": 1})
        or {}
    )
    blk = await db.blocks.find_one({"id": b.get("block_id")}, {"_id": 0, "name": 1}) or {}
    bank = (
        await db.bank_accounts.find_one({"id": p.get("bank_account_id")}, {"_id": 0})
        or await db.bank_accounts.find_one({"is_default": True, "is_active": True}, {"_id": 0})
        or {}
    )
    return {
        "payment": p,
        "number": num,
        "booking": b,
        "customer": c,
        "company": co,
        "project": pr,
        "block": blk,
        "bank": bank,
    }


ID_FIELDS = (("GSTIN", "gstin"), ("PAN", "pan"), ("RERA", "rera_registration"))


def company_gaps(co: dict, has_bank: bool) -> list[str]:
    """R0 fix: what a tax invoice needs from Settings → Company and is still missing."""
    return [k for k, f in ID_FIELDS if not co.get(f)] + ([] if has_bank else ["Bank details"])


def _header(pg: Page, co: dict, title: str, number: str, day: str, extra: list[tuple[str, str]]) -> float:
    pg.band(16, PAGE_H - 92, PAGE_W - 32, 76, "navy")
    pg.emblem(MARGIN + 18, PAGE_H - 52, 17)
    pg.text(MARGIN + 44, PAGE_H - 46, co.get("legal_name") or co.get("name") or "", TYPE["h1"] + 2, "serif_b", "white")
    a = co.get("address") or {}
    addr = ", ".join(x for x in (a.get("line1"), a.get("city"), a.get("state"), a.get("pincode")) if x)
    pg.text(MARGIN + 44, PAGE_H - 59, addr, TYPE["small"], "sans", "gold_soft")
    ids = " · ".join(f"{k} {co[f]}" for k, f in ID_FIELDS if co.get(f))
    pg.text(MARGIN + 44, PAGE_H - 70, ids, TYPE["small"], "sans", "gold_soft")
    gaps = " · ".join(f"{k}: not set" for k, f in ID_FIELDS if not co.get(f))  # never silently omitted
    if gaps:
        x = MARGIN + 44 + (pdfmetrics.stringWidth(ids + " · ", FONTS["sans"], TYPE["small"]) if ids else 0)
        pg.text(x, PAGE_H - 70, gaps, TYPE["small"], "sans", "muted")
    pg.text(PAGE_W - MARGIN, PAGE_H - 44, title, TYPE["h2"] + 1, "serif_b", "gold", "right")
    pg.text(PAGE_W - MARGIN, PAGE_H - 58, number, TYPE["h1"], "sans_b", "white", "right")
    pg.text(PAGE_W - MARGIN, PAGE_H - 70, f"Date {fmt_date(day)}", TYPE["small"], "sans", "gold_soft", "right")
    y = PAGE_H - 108
    for i, (k, v) in enumerate(extra):
        pg.text(MARGIN + i * 180, y, k.upper(), TYPE["small"] - 0.6, "sans_b", "muted")
        pg.text(MARGIN + i * 180, y - 10, v, TYPE["body"], "sans_b", "navy")
    pg.rule(y - 18)
    return y - 32


def _party(pg: Page, y: float, j: dict, with_pan: bool) -> float:
    c, b, pr, blk = j["customer"], j["booking"], j["project"], j["block"]
    fs = b.get("flat_snapshot") or {}
    pan = decrypt_field(c.get("pan_enc")) if with_pan and c.get("pan_enc") else None
    a = c.get("address") or {}
    who = f"{c.get('salutation') or ''} {c.get('full_name') or ''}".strip()
    y1 = pg.label_value(MARGIN, y, "Billed to" if with_pan else "Received from", who, 240)
    y1 = pg.wrap(
        MARGIN,
        y1,
        " · ".join(
            x
            for x in (
                c.get("phone"),
                ", ".join(v for v in (a.get("line1"), a.get("city")) if v) if a else None,
                pan and f"PAN {pan}",
            )
            if x
        ),
        240,
        TYPE["small"],
        "sans",
        "muted",
    )
    prop = f"{pr.get('name', '')} · {blk.get('name') or b.get('block_code') or ''} · Flat {fs.get('flat_number', '')}"
    meta = (
        f"Floor {fs.get('floor', '—')} · {fs.get('flat_type_code') or ''} · {fs.get('saleable_sqft') or '—'} sq ft"
        f" · Booking {b.get('booking_number', '')}"
    )
    y2 = pg.label_value(PAGE_W / 2 + 10, y, "Property", prop, 240)
    y2 = pg.wrap(PAGE_W / 2 + 10, y2, meta, 240, TYPE["small"], "sans", "muted")
    return min(y1, y2) - 8


def _footer(pg: Page, j: dict, code: str, thanks: str | None = None):
    co = j["company"]
    pg.rule(122)
    pg.qr(MARGIN, 52, f"{co.get('public_base_url') or ''}/verify/{code}", 58)
    pg.text(MARGIN + 66, 100, "Verify this document", TYPE["small"], "sans_b", "navy")
    pg.text(MARGIN + 66, 90, f"Code {code}", TYPE["small"], "sans", "muted")
    pg.text(MARGIN + 66, 80, f"Ref {j['payment']['receipt_number']}", TYPE["small"] - 0.8, "sans", "muted")
    if thanks:
        pg.text(PAGE_W / 2, 62, thanks, TYPE["body"], "serif", "emerald", "center")
    pg.rule(78, PAGE_W - MARGIN - 150, PAGE_W - MARGIN, 0.4)
    pg.text(
        PAGE_W - MARGIN,
        68,
        co.get("authorised_signatory_name") or "Authorised signatory",
        TYPE["small"],
        "sans_b",
        "navy",
        "right",
    )
    pg.text(PAGE_W - MARGIN, 58, f"For {co.get('name', '')}", TYPE["small"], "sans", "muted", "right")
    pg.text(
        PAGE_W / 2,
        30,
        "Computer-generated document · amounts in Indian Rupees",
        TYPE["small"] - 1,
        "sans",
        "muted",
        "center",
    )


def _cancel(pg: Page, p: dict):
    rv = p.get("reversal") or {}
    if p.get("status") == "Reversed" or rv:
        pg.stamp(
            f"Cancelled — reversed on {fmt_date(clock.day_of(rv.get('at')))} ({rv.get('reason') or 'no reason given'})"
        )


def render_invoice(j: dict) -> bytes:
    p, b, co = j["payment"], j["booking"], j["company"]
    pct = float(((b.get("pricing") or {}).get("agreement_gst_percent")) or 0)
    L = invoice_lines(p, pct)
    pg = Page(f"Tax invoice-cum-receipt {j['number']['number']}")
    y = _header(pg, co, "TAX INVOICE-CUM-RECEIPT", j["number"]["number"], p["payment_date"],
                [("Place of supply", state_of(co)), ("SAC", co.get("sac") or SAC_DEFAULT), ("GST on account", f"{pct:g} %")])  # fmt: skip  # noqa: E501
    y = _party(pg, y, j, True)
    pg.text(MARGIN, y, "Bills settled by this payment", TYPE["h2"], "serif_b", "navy")
    sac = co.get("sac") or SAC_DEFAULT
    cols = [
        ("Description", 175, "left"),
        ("SAC", 50, "left"),
        ("Taxable value", 85, "right"),
        (f"CGST {pct / 2:g}%", 70, "right"),
        (f"SGST {pct / 2:g}%", 70, "right"),
        ("Total", 77, "right"),
    ]
    rows = [
        [
            r["desc"] + (f" (due {fmt_date(r['due'])})" if r.get("due") else ""),
            sac,
            rupees(r["taxable"]),
            rupees(r["cgst"]),
            rupees(r["sgst"]),
            rupees(r["taxable"] + r["cgst"] + r["sgst"]),
        ]
        for r in L["rows"]
    ]
    t = [sum(r[k] for r in L["rows"]) for k in ("taxable", "cgst", "sgst")]
    y = pg.table(
        MARGIN, y - 6, cols, rows, ["Total settled", "", rupees(t[0]), rupees(t[1]), rupees(t[2]), rupees(sum(t))]
    )
    if L["advance"]:
        a = L["advance"]
        y = pg.wrap(
            MARGIN,
            y - 4,
            f"Advance received — inclusive of GST at {a['pct']:g} % (taxable {rupees(a['taxable'])}"
            f" + GST {rupees(a['gst'])}) = {rupees(a['amount'])}",
            PAGE_W - 2 * MARGIN,
            TYPE["body"],
            "sans_b",
            "emerald",
        )
    y -= 8
    pg.band(MARGIN, y - 40, PAGE_W - 2 * MARGIN, 44, "gold_soft")
    pg.text(MARGIN + 10, y - 14, "AMOUNT RECEIVED", TYPE["small"], "sans_b", "muted")
    pg.text(MARGIN + 10, y - 32, rupees(p["amount_paise"]), TYPE["display"], "sans_b", "navy")
    pg.wrap(
        MARGIN + 190,
        y - 14,
        amount_in_words(p["amount_paise"]),
        PAGE_W - 2 * MARGIN - 200,
        TYPE["body"],
        "serif",
        "ink",
    )
    inst = p.get("instrument") or {}
    pg.text(
        MARGIN + 190,
        y - 34,
        f"Payment method: {p.get('payment_mode_name')}"
        + (f" · Ref {inst.get('number')}" if inst.get("number") else ""),
        TYPE["small"],
        "sans",
        "muted",
    )
    y -= 58
    tt, s = three_of(b), b.get("summary") or {}
    for i, (k, v) in enumerate(
        (
            ("Total deal value", tt["total_deal_value"]),
            ("Total agreement value", tt["total_agreement_value"]),
            ("Total P5 mode", tt["total_p5"]),
            ("Account balance due", s.get("account_due_paise", 0)),
        )
    ):
        pg.text(MARGIN + i * 133, y, k.upper(), TYPE["small"] - 0.6, "sans_b", "muted")
        pg.text(MARGIN + i * 133, y - 12, rupees(v), TYPE["h2"], "sans_b", "emerald" if i == 3 else "navy")
    y -= 30
    bk = j["bank"]
    if not bk:
        pg.text(MARGIN, y, "BANK DETAILS: not set", TYPE["small"] - 0.6, "sans_b", "muted")
    else:
        pg.text(MARGIN, y, "BANK DETAILS", TYPE["small"] - 0.6, "sans_b", "muted")
        pg.text(
            MARGIN,
            y - 11,
            f"{bk.get('account_name') or ''} · {bk.get('bank_name') or ''} {bk.get('branch') or ''}"
            f" · A/c {mask(decrypt_field(bk.get('account_number_enc')))} · IFSC {bk.get('ifsc') or ''}",
            TYPE["small"],
            "sans",
            "ink",
        )
    _cancel(pg, p)
    _footer(pg, j, verify_code("invoice", p["id"]))
    return pg.done()


def render_p5(j: dict) -> bytes:
    p, b, co = j["payment"], j["booking"], j["company"]
    pg = Page(f"P5 receipt {j['number']['number']}")
    y = _header(
        pg,
        co,
        "P5 RECEIPT",
        j["number"]["number"],
        p["payment_date"],
        [("Payment mode", "P5 mode"), ("Booking", b.get("booking_number", ""))],
    )
    y = _party(pg, y, j, False)
    pg.band(MARGIN, y - 70, PAGE_W - 2 * MARGIN, 72, "gold_soft")
    pg.text(PAGE_W / 2, y - 20, "AMOUNT RECEIVED", TYPE["small"], "sans_b", "muted", "center")
    pg.text(PAGE_W / 2, y - 48, rupees(p["amount_paise"]), TYPE["hero"], "sans_b", "navy", "center")
    pg.text(PAGE_W / 2, y - 62, amount_in_words(p["amount_paise"]), TYPE["body"], "serif", "ink", "center")
    y -= 88
    pg.text(MARGIN, y, "Bills settled", TYPE["h2"], "serif_b", "navy")
    allocs = [
        a
        for a in (
            p.get("allocations") or [{"name": "P5 payment", "amount_paise": p["amount_paise"], "kind": "FLAT_VALUE"}]
        )
    ]
    rows = [
        [
            a.get("name") if a.get("kind") != "ADVANCE" else "P5 advance (no open bill)",
            fmt_date(a.get("due_date")) if a.get("due_date") else "—",
            rupees(a["amount_paise"]),
        ]
        for a in allocs
    ]
    y = pg.table(
        MARGIN,
        y - 6,
        [("Instalment", 300, "left"), ("Due date", 110, "left"), ("Amount", 117, "right")],
        rows,
        ["Total", "", rupees(p["amount_paise"])],
    )
    s = b.get("summary") or {}
    y -= 10
    for i, (k, v) in enumerate(
        (
            ("P5 bills raised", s.get("cash_order_raised_paise", 0)),
            ("P5 received", s.get("cash_paid_paise", 0)),
            ("P5 balance", s.get("cash_due_paise", 0)),
        )
    ):
        pg.text(MARGIN + i * 177, y, k.upper(), TYPE["small"] - 0.6, "sans_b", "muted")
        pg.text(MARGIN + i * 177, y - 13, rupees(v), TYPE["h1"], "sans_b", "emerald" if i == 2 else "navy")
    _cancel(pg, p)
    _footer(pg, j, verify_code("p5receipt", p["id"]), "Thank you — we look forward to handing over your home.")
    return pg.done()


def render(j: dict) -> tuple[bytes, str]:
    if j["number"]["series"] == "p5":
        return render_p5(j), f"P5-receipt-{j['number']['number'].replace('/', '-')}.pdf"
    return render_invoice(j), f"Tax-invoice-{j['number']['number'].replace('/', '-')}.pdf"
