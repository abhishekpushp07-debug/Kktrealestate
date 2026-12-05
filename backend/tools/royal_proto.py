"""3R-D REQ-641 prototype: the royal company-summary KPI page and one section page (towers table) from the real
Whole-company book, exported as PDF + 2x PNGs beside the owner's samples. Usage: python tools/royal_proto.py <out_dir>"""

import asyncio
import io
import os
import sys
import time

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from db import db
from reports_universal import engine as E
from reports_universal import royal as R
from reports_universal import views as V
from reports_universal.viz import short
from services.elite.style import FONTS, register_fonts

M = R.MEASURE
FINAL = "--final" in sys.argv
INSET = "--inset" in sys.argv or FINAL


def tick(c, x, y, txt, size, right=False):
    """Text + ✓ from the symbol font (the sans has no dingbats)."""
    tw = c.stringWidth(txt, FONTS["sans"], size) + c.stringWidth("✓", "EliteSym", size)
    x0 = x - tw if right else x
    c.setFont(FONTS["sans"], size)
    c.drawString(x0, y, txt)
    c.setFont("EliteSym", size)
    c.setFillColor(R.MEASURE["p5"])
    c.drawString(x0 + c.stringWidth(txt, FONTS["sans"], size), y, "✓")
    c.setFillColor(R.MEASURE["navy"])


def header(c, w, h, title, kicker, as_of, company):
    F = (FONTS["sans"], FONTS["sans_b"])
    c.setFillColor(M["navy"])
    c.setFont(F[1], 8)
    c.drawString(36, h - 34, company.upper())
    c.setFont(F[0], 7)
    tick(c, w - 36, h - 34, f"As of {as_of} · Ties to ledger ", 7, right=True)
    R.diamond(c, 46, h - 70, 9)
    c.setFont(FONTS["serif_b"], 22)
    c.drawString(62, h - 78, title)
    c.setFont(F[0], 8.5)
    c.setFillColor(R.dark(M["order"], 0.2))
    c.drawString(62, h - 92, kicker)


def footer(c, w, n, total, code):
    c.setFont(FONTS["sans"], 7)
    c.setFillColor(M["navy"])
    tick(c, 36, 26, f"{code} · Ties to ledger ", 7)
    c.drawRightString(w - 36, 26, f"Page {n} of {total}")


def page_summary(c, b, meta):
    w, h = A4
    F = (FONTS["sans"], FONTS["sans_b"])
    ln = b["sections"]["exec"]["lines"]["All"]
    R.page_wash(c, w, h)
    header(c, w, h, "Company summary", "Whole company · every project, every tower", meta["as_of"], meta["company"])
    # hexagon cluster around DUE
    R.frost_card(c, 30, h - 420, w - 60, 312)
    R.diamond(c, 50, h - 132, 6, M["order"])
    c.setFillColor(M["navy"])
    c.setFont(F[1], 10.5)
    c.drawString(62, h - 136, "Where the money stands")
    cx, cy, r = w / 2, h - 270, 58
    dx, dy = r * 1.62, r * 0.95
    R.hexagon(
        c, cx, cy, r * 1.12, M["due"], "Balance due", short(ln["total_due"]), "to collect", F, vsize=21, inset=INSET
    )
    for (ox, oy), key, lab, val in [((-dx, dy), "agreement", "Agreement", ln["total_agreement_value"]),
                                     ((dx, dy), "order", "Order value", ln["total_deal_value"]),
                                     ((-dx, -dy), "p5", "P5 mode\nreceived", ln["cash_received"]),
                                     ((dx, -dy), "account", "Account\nreceived", ln["account_received"])]:  # fmt: skip
        R.hexagon(c, cx + ox, cy + oy, r * 0.92, M[key], lab, short(val), "", F, vsize=15, inset=INSET)
    # cube row
    rate = ln["received"] * 100 / ln["bills_raised"] if ln["bills_raised"] else 0
    cubes = [("navy", "Flats booked", f"{ln['units']:,}", f"of {b['sections']['towers']['total']['flats']} flats"),
             ("order", "Bills raised", short(ln["bills_raised"]), "to date"),
             ("p5", "Collection rate", f"{rate:.1f} %", f"received {short(ln['received'])}"),
             ("due", "Overdue", short(ln["overdue_amount"]), "past due date")]  # fmt: skip
    cw, gap, y0 = (w - 60 - 3 * 12) / 4, 12, h - 520
    for i, (k, lab, val, sub) in enumerate(cubes):
        R.cube(c, 30 + i * (cw + gap), y0, cw, 74, M[k], lab, val, sub, F, inset=INSET)
    # project-wise recessed lines
    R.frost_card(c, 30, 56, w - 60, h - 560 - 56)
    R.diamond(c, 50, h - 580, 6, M["agreement"])
    c.setFillColor(M["navy"])
    c.setFont(F[1], 10.5)
    c.drawString(62, h - 584, "Project-wise")
    proj = {}
    for t in b["sections"]["towers"]["rows"]:
        p = proj.setdefault(t["project"], {"flats": 0, "units": 0, "deal": 0, "due": 0, "rec": 0})
        p["flats"] += t["flats"]
        p["units"] += t["units"]
        p["deal"] += t["total_deal_value"]
        p["due"] += t["total_due"]
        p["rec"] += t.get("received", 0)
    y = h - 610
    for name, p in sorted(proj.items(), key=lambda kv: -kv[1]["deal"]):
        R.recessed(c, 44, y - 30, w - 88, 34)
        c.setFillColor(M["navy"])
        c.setFont(F[1], 9)
        c.drawString(56, y - 17, name)
        c.setFont(F[0], 7.4)
        c.drawString(56, y - 26, f"{p['units']} of {p['flats']} flats booked")
        for j, (lab, v, col) in enumerate([("Order", p["deal"], "order"), ("Received", p["rec"], "p5"),
                                           ("Due", p["due"], "due")]):  # fmt: skip
            xx = w - 88 - 3 * 96 + j * 96 + 8
            c.setFillColor(R.dark(M[col], 0.1))
            c.setFont(F[0], 6.4)
            c.drawRightString(xx + 70, y - 11, lab.upper())
            c.setFont(F[1], 11)
            c.drawRightString(xx + 70, y - 25, short(v))
        y -= 42
    footer(c, w, 1, 2, meta["code"])


def page_towers(c, b, meta):
    w, h = A4
    F = (FONTS["sans"], FONTS["sans_b"])
    T = b["sections"]["towers"]
    R.page_wash(c, w, h)
    header(c, w, h, "Towers side by side", "Each tower from flats to balance due", meta["as_of"], meta["company"])
    top = h - 112
    card_h = 46 + 17 * (len(T["rows"]) + 2) + 26
    R.frost_card(c, 30, top - card_h, w - 60, card_h)
    widths = [100, 102, 38, 42, 72, 72, 81]
    head = ["Tower", "Project", "Flats", "Booked", "Order value", "Received", "Balance due"]
    rows = [[t["tower"][:20], t["project"][:20], t["flats"], t["units"], short(t["total_deal_value"]),
             short(t.get("received", 0)), short(t["total_due"])] for t in T["rows"]]  # fmt: skip
    tt = T["total"]
    total = ["All towers", "", tt["flats"], tt["units"], short(tt["total_deal_value"]), short(tt.get("received", 0)),
             short(tt["total_due"])]  # fmt: skip
    R.diamond(c, 50, h - 140, 6, M["order"])
    c.setFillColor(M["navy"])
    c.setFont(F[1], 10.5)
    c.drawString(62, h - 144, "Tower-wise")
    y = R.table(c, 44, h - 160, widths, head, rows, M["order"], F, money=(4, 5, 6), total=total)
    if T.get("collapsed"):
        c.setFont(F[0], 7.2)
        c.setFillColor(R.dark(M["order"], 0.3))
        c.drawString(46, y - 14, f"Not shown: {T['collapsed']}")
    # tower-wise recessed lines with a progress bar per tower
    y2 = top - card_h - 24
    R.frost_card(c, 30, y2 - 60 - 52 * len(T["rows"]), w - 60, 60 + 52 * len(T["rows"]))
    R.diamond(c, 50, y2 - 26, 6, M["agreement"])
    c.setFillColor(M["navy"])
    c.setFont(F[1], 10.5)
    c.drawString(62, y2 - 30, "Sales and construction, tower by tower")
    yy = y2 - 52
    for t in T["rows"]:
        R.recessed(c, 44, yy - 40, w - 88, 44)
        c.setFillColor(M["navy"])
        c.setFont(F[1], 9.5)
        c.drawString(56, yy - 16, t["tower"])
        c.setFont(F[0], 7.2)
        c.drawString(
            56, yy - 27, f"{t['project']} · {t['units']} of {t['flats']} booked · {t['progress_pct']:g} % built"
        )
        bx, bw = 300, w - 88 - 300 + 30
        for k, (lab, frac, col) in enumerate([("Booked", t["units"] / t["flats"] if t["flats"] else 0, "order"),
                                               ("Built", (t["progress_pct"] or 0) / 100, "p5")]):  # fmt: skip
            by = yy - 16 - k * 13
            R.grad_rr(c, bx, by - 2, bw, 7, 3.5, R.light(M[col], 0.86), R.light(M[col], 0.8))
            if frac > 0:
                R.grad_rr(c, bx, by - 2, max(7, bw * frac), 7, 3.5, R.light(M[col], 0.15), R.dark(M[col], 0.15))
            c.setFont(F[0], 6.2)
            c.setFillColor(R.dark(M[col], 0.2))
            c.drawRightString(bx - 6, by - 1, lab.upper())
        yy -= 52
    footer(c, w, 2, 2, meta["code"])


async def main(out):
    register_fonts()
    u = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    ds = await E.dataset(u, {})
    b = V.build({}, ds, ["exec", "towers"])
    co = await db.companies.find_one({"id": u["company_id"]}, {"_id": 0, "name": 1}) or {}
    meta = {"as_of": ds["as_of"], "company": co.get("name") or "KKT Constructions", "code": "R1-CS"}
    t0 = time.perf_counter()
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4, invariant=1)
    page_summary(c, b, meta)
    c.showPage()
    page_towers(c, b, meta)
    c.showPage()
    c.save()
    ms = round((time.perf_counter() - t0) * 1000)
    os.makedirs(out, exist_ok=True)
    open(f"{out}/{'royal_final' if FINAL else 'royal_proto' + ('_inset' if INSET else '')}.pdf", "wb").write(
        buf.getvalue()
    )
    return {"ms": ms, "bytes": len(buf.getvalue()), "line": b["sections"]["exec"]["lines"]["All"]}


if __name__ == "__main__":
    r = asyncio.run(main(sys.argv[1]))
    print({"ms": r["ms"], "bytes": r["bytes"]})
