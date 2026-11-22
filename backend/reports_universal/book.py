"""R1-C: the PDF book (reportlab platypus, vector charts, Noto fonts with ₹) and the Excel workbook (openpyxl write-only)."""

import hashlib
import io

from openpyxl import Workbook
from openpyxl.styles import Font
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate,
    CondPageBreak,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,  # fmt: skip
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from reports_universal import engine as E
from reports_universal.engine import money as inr  # JRN-282: the book follows the view's money scale
from services.elite.style import FONTS, PALETTE, register_fonts
from services.pdf import fmt_date

register_fonts()
import os as _os

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(
    TTFont("EliteSym", _os.path.join(_os.path.dirname(__file__), "..", "docs", "fonts", "DejaVuSans.ttf"))
)
SYM = "EliteSym"  # ✓ ◆ (Noto has no dingbats)
TICK = f"<font name='{SYM}'>✓</font>"
SANS, SANS_B, SERIF_B = FONTS["sans"], FONTS["sans_b"], FONTS["serif_b"]
NAVY, GOLD, IVORY, INK = PALETTE["navy"], PALETTE["gold"], PALETTE["ivory"], PALETTE["ink"]
MUTED = PALETTE.get("muted", INK)
H1 = ParagraphStyle("h1", fontName=SERIF_B, fontSize=17, leading=21, textColor=NAVY, spaceAfter=6)
H2 = ParagraphStyle("h2", fontName=SANS_B, fontSize=10.5, leading=14, textColor=NAVY, spaceBefore=8, spaceAfter=4)
BODY = ParagraphStyle("b", fontName=SANS, fontSize=8.6, leading=12, textColor=INK)
INS = ParagraphStyle("i", parent=BODY, leftIndent=10, bulletIndent=0, textColor=NAVY)
COLORS = [NAVY, GOLD, PALETTE.get("emerald", NAVY), PALETTE.get("gold_soft", GOLD), MUTED]


def verify_code(sel: dict, stamp: str) -> str:
    return hashlib.sha256(repr((sorted(sel.items()), stamp)).encode()).hexdigest()[-10:].upper()


class Book(BaseDocTemplate):
    def __init__(self, buf, meta):
        super().__init__(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=58, bottomMargin=48,
                         title=meta["title"], author=meta["company"], invariant=1)  # fmt: skip
        self.meta = meta
        p = Frame(36, 48, A4[0] - 72, A4[1] - 106, id="p")
        lw, lh = landscape(A4)
        l = Frame(36, 48, lw - 72, lh - 106, id="l")
        self.addPageTemplates([PageTemplate("cover", [Frame(0, 0, *A4)], onPage=self._cover),
                               PageTemplate("portrait", [p], onPage=self._hf, pagesize=A4),
                               PageTemplate("landscape", [l], onPage=self._hf, pagesize=landscape(A4))])  # fmt: skip

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == "h1":
            t = f.getPlainText()
            key = f"s{self.seq.nextf('bm')}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(t, key, 0)
            self.notify("TOCEntry", (0, t, self.page, key))

    def _cover(self, c, doc):
        m, (w, h) = self.meta, A4
        c.setFillColor(NAVY)
        c.rect(0, 0, w, h, stroke=0, fill=1)
        c.setStrokeColor(GOLD)
        c.setLineWidth(0.6)
        c.rect(24, 24, w - 48, h - 48, stroke=1, fill=0)
        cx, cy, r = w / 2, h - 230, 34  # faceted diamond
        pts = [(cx, cy + r), (cx + r * 0.8, cy + r * 0.25), (cx, cy - r), (cx - r * 0.8, cy + r * 0.25)]
        p = c.beginPath()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        p.close()
        c.setFillColor(GOLD)
        c.drawPath(p, stroke=0, fill=1)
        c.setStrokeColor(NAVY)
        for a, b in ((pts[1], pts[3]), (pts[0], (cx, cy + r * 0.25)), ((cx, cy + r * 0.25), pts[2])):
            c.line(*a, *b)
        c.setFillColor(IVORY)
        c.setFont(SERIF_B, 30)
        c.drawCentredString(cx, h - 330, m["title"])
        c.setFont(SANS, 11)
        c.setFillColor(GOLD)
        c.drawCentredString(cx, h - 356, m["company"])
        c.setFillColor(IVORY)
        c.setFont(SANS, 9)
        for i, line in enumerate(_lines(m["scope"], 90)):
            c.drawCentredString(cx, h - 390 - i * 13, line)
        txt = f"As of {m['as_of']} · {m['code']} · verify {m['verify']} · Ties to ledger "
        c.drawCentredString(cx - 5, 90, txt)
        c.setFont(SYM, 9)
        c.drawString(cx - 5 + c.stringWidth(txt, SANS, 9) / 2, 90, "✓")

    def _hf(self, c, doc):
        m, (w, h) = self.meta, c._pagesize
        c.saveState()
        c.setStrokeColor(GOLD)
        c.setLineWidth(0.4)
        c.line(36, h - 40, w - 36, h - 40)
        c.line(36, 38, w - 36, 38)
        c.setFont(SANS_B, 8)
        c.setFillColor(NAVY)
        c.drawString(36, h - 32, m["company"])
        c.setFont(SANS, 7)
        c.setFillColor(INK)
        c.drawRightString(w - 36, h - 32, f"{m['title']} · as of {m['as_of']}")
        c.drawString(36, h - 50, _lines(m["scope"], 150)[0])
        foot = f"{m['code']} · verify {m['verify']} · Ties to ledger "
        c.drawString(36, 26, foot)
        c.setFont(SYM, 7)
        c.drawString(36 + c.stringWidth(foot, SANS, 7), 26, "✓")
        c.drawRightString(w - 36, 26, f"Page {doc.page} of {m.get('pages') or '…'}")
        c.restoreState()


def _lines(s, n):
    out, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur] if cur else out or [""]


def _tbl(head, rows, widths=None, money=()):
    data = [head] + [[inr(v) if i in money and isinstance(v, int) else ("—" if v in (None, "") else str(v))
                      for i, v in enumerate(r)] for r in rows]  # fmt: skip
    card = len(rows) == 1 and widths is None  # one-row figure card: equal columns across the page, all right-aligned
    if card:
        widths = [480 / len(head)] * len(head)
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT" if card else "CENTER")
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), SANS_B, 7.4), ("FONT", (0, 1), (-1, -1), SANS, 7.4),
        ("TEXTCOLOR", (0, 0), (-1, 0), NAVY), ("LINEBELOW", (0, 0), (-1, 0), 0.6, GOLD),
        ("LINEBELOW", (0, 1), (-1, -1), 0.2, GOLD), ("ALIGN", (0 if card else 1, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
    ]))  # fmt: skip
    return t


def _pie(items, label, value):
    d = Drawing(240, 150)
    p = Pie()
    p.x, p.y, p.width, p.height = 10, 10, 120, 120
    p.data = [max(i[value], 0) or 0.0001 for i in items]
    p.labels = None
    p.slices.strokeColor = IVORY
    for i in range(len(items)):
        p.slices[i].fillColor = COLORS[i % len(COLORS)]
    d.add(p)
    for i, it in enumerate(items):
        d.add(
            String(
                145,
                125 - i * 13,
                f"{it[label]}  {it[value]:,}",
                fontName=SANS,
                fontSize=7,
                fillColor=COLORS[i % len(COLORS)],
            )
        )
    return d


def _bars(cats, series, names, w=480, h=170):
    d = Drawing(w, h)
    b = VerticalBarChart()
    b.x, b.y, b.width, b.height = 40, 30, w - 60, h - 50
    b.data = series or [[0]]
    b.categoryAxis.categoryNames = cats or [""]
    b.categoryAxis.labels.fontName = b.valueAxis.labels.fontName = SANS
    b.categoryAxis.labels.fontSize = b.valueAxis.labels.fontSize = 6
    b.valueAxis.labelTextFormat = (
        (lambda v: f"₹{v / 1e9:,.1f} Cr" if abs(v) >= 1e8 else f"₹{v / 100:,.0f}")
        if E.SCALE.get() == "exact"
        else (lambda v: inr(int(v)))
    )
    b.categoryAxis.style = "stacked"
    for i in range(len(series)):
        b.bars[i].fillColor = COLORS[i % len(COLORS)]
    d.add(b)
    for i, n in enumerate(names):
        d.add(String(40 + i * 90, h - 12, n, fontName=SANS, fontSize=7, fillColor=COLORS[i % len(COLORS)]))
    return d


def _kv(x):
    return inr(x["value"]) if x["kind"] == "money" else f"{x['value']:,}"


def _chg(x):
    """JRN-282 change chip under a KPI: ▲ / ▼ amount (%) vs the compared date."""
    if x.get("prev") is None:
        return ""
    d = x["change"]
    arrow = "▲" if d > 0 else "▼" if d < 0 else "="
    amt = inr(abs(d)) if x["kind"] == "money" else f"{abs(d):,}"
    return f"<br/><font size=6.4 color='#1F6F5C'>{arrow} {amt} ({abs(x['change_pct'])} %) vs {x['vs']}</font>"


def _kpis(k):
    cells = [[Paragraph(f"<font size=6.6 color='#8A7A55'>{x['label'].upper()}</font><br/><font name='{SERIF_B}' size=11.5>"
                        f"{_kv(x)}</font>"
                        + (f"<br/><font size=6.4>{x['sub']}</font>" if x.get("sub") else "") + _chg(x), BODY)
              for x in k[i:i + 4]]
             for i in range(0, len(k), 4)]  # fmt: skip
    t = Table(cells, colWidths=[130] * 4)
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.4, GOLD), ("INNERGRID", (0, 0), (-1, -1), 0.3, GOLD),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))  # fmt: skip
    return t


CUST_HEAD = [
    "Booking",
    "Customer",
    "Flat",
    "Deal value",
    "Bills raised",
    "P5 recd",
    "Account recd",
    "Balance due",
    "Advance",
    "Days",
]


def _crow(r):
    return [r["booking_number"], r["customer_name"], f"{r['tower']} {r['flat']}", r["total_deal_value"], r["bills_raised"],
            r["cash_received"], r["account_received"], r["total_due"], r["advance_total"], r.get("days_overdue") or 0]  # fmt: skip


def story(b: dict, keys: list[str], progress=None) -> list:
    S, st = b["sections"], [NextPageTemplate("portrait"), PageBreak()]
    names = dict(E.SECTIONS)
    if "contents" in keys:
        toc = TableOfContents()
        toc.levelStyles = [ParagraphStyle("t", fontName=SANS, fontSize=9.5, leading=15, textColor=NAVY)]
        st += [Paragraph("Contents", ParagraphStyle("c", parent=H1)), toc, PageBreak()]

    def head(k):
        return [CondPageBreak(300), Paragraph(names[k], H1)]

    def ins(lst):
        return [Paragraph(f"<font name='{SYM}' color='#B8954A'>◆</font>  {s}", INS) for s in lst]

    MON = (3, 4, 5, 6, 7, 8)
    for k in keys:
        if k not in S:
            continue
        x = S[k]
        if k == "exec":
            st += head(k) + ins(x["insights"]) + [Spacer(1, 6), _kpis(x["kpis"]), Paragraph("Regular / Family / All", H2),
                  _tbl(["", "Bookings", "Deal value", "Bills raised", "Received", "Balance due", "Advance"],
                       [[n, v["units"], v["total_deal_value"], v["bills_raised"], v["received"], v["total_due"], v["advance_total"]]
                        for n, v in x["lines"].items()], money=(2, 3, 4, 5, 6))]  # fmt: skip
        elif k == "money":
            st += (
                head(k)
                + ins(x["insights"])
                + [
                    _bars(
                        [w["step"] for w in x["waterfall"]],
                        [[w["value"] for w in x["waterfall"]]],
                        ["Deal → billed → received → due"],
                    ),
                    _tbl(
                        ["Source", "Amount"],
                        [[s["source"], s["value"]] for s in x["sources"]] + [["Money from all sources", x["total"]]],
                        money=(1,),
                    ),
                ]
            )
        elif k == "loan":
            st += head(k) + [
                _tbl(
                    ["Bank", "Account", "Sanction", "Rate %"],
                    [[l["bank"], l["account_no"], l["sanction"], l["rate"]] for l in x["loans"]],
                    money=(2,),
                ),
                Paragraph("Disbursements", H2),
                _tbl(
                    ["Date", "Tower", "Amount"],
                    [[fmt_date(d["date"]), d["tower"], d["amount"]] for d in x["disbursements"]],
                    money=(2,),
                ),
            ]
        elif k == "inventory":
            st += head(k) + [
                _pie(x["donut"], "status", "count"),
                Paragraph("Flat-type mix", H2),
                _tbl(["Type", "Flats", "Sold"], [[r["type"], r["flats"], r["sold"]] for r in x["bhk"]]),
                Paragraph(
                    f"Area sold {x['area_sold']:,} sq ft · realised {inr(x['rate_per_sqft'])} per sq ft · unsold stock {inr(x['unsold_value'])}",
                    BODY,
                ),
            ]
        elif k == "collections":
            ms = x["months"][-12:]
            st += head(k) + [
                _bars(
                    [m["month"] for m in ms],
                    [[m[n] for m in ms] for n in ("P5 mode", "Account", "Home loan")],
                    ["P5 mode", "Account", "Home loan"],
                ),
                _tbl(
                    ["Method", "Receipts", "Amount"],
                    [[m["method"], m["count"], m["amount"]] for m in x["methods"]],
                    money=(2,),
                ),
            ]
        elif k == "dues":
            st += head(k) + [
                _tbl(
                    ["Tower", *E.BAND_LABEL.values()],
                    [[h["tower"], *(h[v] for v in E.BAND_LABEL.values())] for h in x["heat"]],
                    money=(1, 2, 3, 4),
                ),
                Paragraph("Top 20 balances due", H2),
                _tbl(CUST_HEAD, [_crow(r) for r in x["top"]], money=MON),
            ]
        elif k == "advances":
            st += head(k) + [
                _tbl(CUST_HEAD, [_crow(r) for r in x["advances"][:200]], money=MON),
                Paragraph("Refunds owed", H2),
                _tbl(
                    ["Booking", "Customer", "Owed"],
                    [[r["booking_number"], r["customer_name"], r["owed"]] for r in x["refunds"]],
                    money=(2,),
                ),
            ]
        elif k == "towers":
            st += [
                NextPageTemplate("landscape"),
                PageBreak(),
                Paragraph(names[k], H1),
                _tbl(
                    [
                        "Project",
                        "Tower",
                        "Flats",
                        "Regular",
                        "Family",
                        "Left",
                        "Area sqft",
                        "Deal value",
                        "Bills raised",
                        "P5 recd",
                        "Account (self)",
                        "Home loan",
                        "Balance due",
                        "Advance",
                    ],
                    [
                        [
                            t["project"],
                            t["tower"],
                            t["flats"],
                            t["sold_regular"],
                            t["sold_family"],
                            t["remaining"],
                            t["area_sqft"],
                            t["total_deal_value"],
                            t["bills_raised"],
                            t["cash_received"],
                            t["account_self"],
                            t["home_loan"],
                            t["total_due"],
                            t["advance_total"],
                        ]
                        for t in x["rows"] + [x["total"]]
                    ],
                    money=(7, 8, 9, 10, 11, 12, 13),
                ),
            ]
            if x["collapsed"]:
                st.append(Paragraph(x["collapsed"], BODY))
            st += [NextPageTemplate("portrait"), PageBreak()]
        elif k == "customers":
            st += head(k)
            for label, rows in (("Regular customers", x["regular"]), ("Family customers", x["family"])):
                if not rows:
                    continue
                st += [Paragraph(label, H2)]
                for i, r in enumerate(rows):
                    st += [
                        KeepTogether(
                            [
                                Paragraph(
                                    f"{r['customer_name']} · {r['booking_number']} · {r['tower']} {r['flat']}", H2
                                ),
                                _tbl(
                                    ["Total deal value", "Total agreement value", "Total P5 mode", "Bills raised"],
                                    [
                                        [
                                            r["total_deal_value"],
                                            r["total_agreement_value"],
                                            r["total_p5"],
                                            r["bills_raised"],
                                        ]
                                    ],
                                    money=(0, 1, 2, 3),
                                ),
                                Spacer(1, 4),
                                _tbl(
                                    [
                                        "Received P5",
                                        "Received Account",
                                        "Balance due",
                                        "Advance",
                                        "Overdue days",
                                        "Next due",
                                    ],
                                    [
                                        [
                                            r["cash_received"],
                                            r["account_received"],
                                            r["total_due"],
                                            r["advance_total"],
                                            r.get("days_overdue") or 0,
                                            fmt_date(r.get("next_due_date")) if r.get("next_due_date") else "—",
                                        ]
                                    ],
                                    money=(0, 1, 2, 3),
                                ),
                                Spacer(1, 4),
                                _tbl(
                                    ["0–30", "31–60", "61–90", "90+", "Status"],
                                    [[*(r[b] for b in E.BANDS), r["final_status"]]],
                                    money=(0, 1, 2, 3),
                                ),
                                Paragraph(
                                    f"Balance by share: P5 mode {inr(r['cash_dues'] or 0)} · Account {inr(r['account_dues'] or 0)}",
                                    BODY,
                                ),
                            ]
                        ),
                        PageBreak(),
                    ]
                    if progress and i % 50 == 0:
                        progress(i, len(rows))
                st += [Paragraph(f"{label}: total", H2)]
            st += [
                _tbl(
                    ["", "Bookings", "Deal value", "Bills raised", "Received", "Balance due", "Advance"],
                    [
                        [
                            n,
                            v["units"],
                            v["total_deal_value"],
                            v["bills_raised"],
                            v["received"],
                            v["total_due"],
                            v["advance_total"],
                        ]
                        for n, v in x["lines"].items()
                    ],
                    money=(2, 3, 4, 5, 6),
                )
            ]
        elif k == "definitions":
            st += (
                head(k)
                + [Paragraph(f"<b>{a}</b> — {d}", BODY) for a, d in x["items"]]
                + [
                    Paragraph(
                        "Not offered yet (data arrives in a later phase): " + ", ".join(x["not_offered"]) + ".", BODY
                    )
                ]
            )
    if "checks" in keys:
        st += [
            CondPageBreak(200),
            Paragraph(names["checks"], H1),
            _tbl(
                ["Check", "Figure", "Compared with", "Result"],
                [
                    [c["check"], c["a"], c["b"], Paragraph(TICK if c["ok"] else f"<font name='{SYM}'>✗</font>", BODY)]
                    for c in b["ties"]
                ],
            ),
        ]
    return st


def pdf(b: dict, keys: list[str], meta: dict, progress=None) -> bytes:
    """Two passes: the first counts pages (and fills the contents), the second prints 'page x of y'."""
    for _ in range(2):
        buf = io.BytesIO()
        doc = Book(buf, meta)
        doc.multiBuild(story(b, keys, progress))
        meta["pages"] = doc.page
    return buf.getvalue()


XLSX_SKIP = ("cover", "contents")  # book furniture: no sheet
XL_CUST = ["Booking", "Customer", "Type", "Tower", "Flat", "Deal value", "Bills raised", "P5 recd", "Account recd",
           "Balance due", "Advance", "Days overdue", *E.BAND_LABEL.values()]  # fmt: skip


def _xl_cust(r):
    return [r["booking_number"], r["customer_name"], r["customer_type"], r["tower"], r["flat"],
            *(r[k] / E.divisor() for k in ("total_deal_value", "bills_raised", "cash_received", "account_received",
                                           "total_due", "advance_total")),
            r.get("days_overdue") or 0, *((r.get(b) or 0) / E.divisor() for b in E.BANDS), r["booking_id"]]  # fmt: skip


def sheet_names(keys: list[str]) -> list[str]:
    """One sheet per selected section (after the Summary sheet), in section order."""
    lab = dict(E.SECTIONS)
    return ["Summary"] + [lab[k][:31] for k, _ in E.SECTIONS if k in keys and k not in XLSX_SKIP]


def xlsx(b: dict, base_url: str, keys: list[str]) -> bytes:
    wb = Workbook(write_only=True)
    S = b["sections"]
    lab = dict(E.SECTIONS)
    D = E.divisor()
    unit = dict(E.SCALES.values()).get(D) if D != 100 else None
    money = f'"₹"#,##0.00" {unit}"' if unit else "[>=10000000]₹##\\,##\\,##\\,##0;[>=100000]₹##\\,##\\,##0;₹##,##0"
    CM = tuple(range(5, 11)) + (12, 13, 14, 15)

    def sheet(name, head, rows, mcols=(), link_col=None, ws=None, totals=True):
        if ws is None:
            ws = wb.create_sheet(name[:31])
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = f"A1:{chr(64 + len(head))}{len(rows) + 2}"
        ws.append([_cell(ws, h, bold=True) for h in head])
        for r in rows:
            ws.append(
                [
                    _cell(
                        ws,
                        v,
                        fmt=money if i in mcols else None,
                        link=(base_url + f"/bookings/{r[-1]}" if i == link_col else None),
                    )
                    for i, v in enumerate(r[:-1] if link_col is not None else r)
                ]
            )
        if totals and mcols and rows:
            ws.append(
                [_cell(ws, "Total", bold=True)]
                + [
                    _cell(ws, sum((r[i] or 0) for r in rows), fmt=money, bold=True) if i in mcols else None
                    for i in range(1, len(head))
                ]
            )
        return ws

    ws = wb.create_sheet("Summary")
    ws.append([b["scope"]])
    ws.append([f"As of {b['as_of']} · Ties to ledger ✓ · amounts in " + (f"₹ {unit}" if unit else "full rupees")])
    for c in b["ties"]:
        ws.append([c["check"], c["a"], c["b"], "✓" if c["ok"] else "✗"])
    for k, _ in E.SECTIONS:
        if k not in keys or k in XLSX_SKIP:
            continue
        name, x = lab[k], S.get(k)
        if k == "exec":
            cmp = b.get("compare")
            sheet(name, ["KPI", "Value"] + ([f"As of {cmp['as_of']} ({cmp['label']})", "Change", "Change %"] if cmp else []),
                  [[q["label"], *((v / D if q["kind"] == "money" else v) for v in
                                  ([q["value"], q["prev"], q["change"]] if cmp and "prev" in q else [q["value"]])),
                    *([q["change_pct"]] if cmp and "prev" in q else [])] for q in x["kpis"]],
                  mcols=(1, 2, 3) if cmp else (), totals=False)  # fmt: skip
        elif k == "money":
            sheet(name, ["Step / source", "Amount"],
                  [[w["step"], w["value"] / D] for w in x["waterfall"]] + [["", None]]
                  + [[w["source"], w["value"] / D] for w in x["sources"]] + [["Money from all sources", x["total"] / D]],
                  mcols=(1,), totals=False)  # fmt: skip
        elif k == "loan":
            ws2 = sheet(name, ["Bank", "Account", "Sanction", "Rate %"],
                        [[q["bank"], q["account_no"], q["sanction"] / D, q["rate"]] for q in x["loans"]], mcols=(2,))  # fmt: skip
            ws2.append([])
            sheet(name, ["Date", "Tower", "Disbursed"], [[d["date"], d["tower"], d["amount"] / D] for d in x["disbursements"]],
                  mcols=(2,), ws=ws2)  # fmt: skip
        elif k == "inventory":
            ws2 = sheet(name, ["Status", "Flats"], [[d["status"], d["count"]] for d in x["donut"]], totals=False)
            ws2.append([])
            sheet(
                name,
                ["Type", "Flats", "Sold"],
                [[q["type"], q["flats"], q["sold"]] for q in x["bhk"]],
                ws=ws2,
                totals=False,
            )
        elif k == "collections":
            sheet(name, ["Month", "P5 mode", "Account", "Home loan"],
                  [[m["month"], m["P5 mode"] / D, m["Account"] / D, m["Home loan"] / D] for m in x["months"]], mcols=(1, 2, 3))  # fmt: skip
        elif k == "dues":
            ws2 = sheet(name, ["Tower", *E.BAND_LABEL.values()],
                        [[h["tower"], *(h[v] / D for v in E.BAND_LABEL.values())] for h in x["heat"]], mcols=(1, 2, 3, 4))  # fmt: skip
            ws2.append([])
            sheet(name, XL_CUST, [_xl_cust(r) for r in x["top"]], mcols=CM, link_col=0, ws=ws2, totals=False)
        elif k == "advances":
            ws2 = sheet(name, XL_CUST, [_xl_cust(r) for r in x["advances"]], mcols=CM, link_col=0)
            ws2.append([])
            sheet(name, ["Booking", "Customer", "Refund owed"],
                  [[r["booking_number"], r["customer_name"], r["owed"] / D] for r in x["refunds"]], mcols=(2,), ws=ws2)  # fmt: skip
        elif k == "towers":
            sheet(name, ["Project", "Tower", "Flats", "Regular", "Family", "Left", "Deal value", "Bills raised", "Received",
                         "Balance due", "Advance"],
                  [[t["project"], t["tower"], t["flats"], t["sold_regular"], t["sold_family"], t["remaining"],
                    *(t[q] / D for q in ("total_deal_value", "bills_raised", "received", "total_due", "advance_total"))]
                   for t in x["rows"]], mcols=(6, 7, 8, 9, 10))  # fmt: skip
        elif k == "customers":
            sheet(name, XL_CUST, [_xl_cust(r) for r in x["regular"] + x["family"]], mcols=CM, link_col=0)
        elif k == "checks":
            sheet(name, ["Check", "Book", "Existing report", "Ties"],
                  [[c["check"], c["a"], c["b"], "✓" if c["ok"] else "✗"] for c in b["ties"]], totals=False)  # fmt: skip
        elif k == "definitions":
            sheet(name, ["Term", "Meaning"], [list(d) for d in x["items"]] + [["Not offered yet", ", ".join(x["not_offered"])]],
                  totals=False)  # fmt: skip
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _cell(ws, v, fmt=None, bold=False, link=None):
    from openpyxl.cell import WriteOnlyCell

    c = WriteOnlyCell(ws, value=v)
    if fmt:
        c.number_format = fmt
    if bold:
        c.font = Font(bold=True)
    if link:
        c.hyperlink = link
        c.font = Font(color="1F4E79", underline="single")
    return c
