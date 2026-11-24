"""R1-C: the PDF book (reportlab platypus, vector charts, Noto fonts with ₹) and the Excel workbook (openpyxl write-only)."""

import hashlib
import io

from openpyxl import Workbook
from openpyxl.styles import Font, GradientFill, PatternFill
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    BaseDocTemplate,
    CondPageBreak,
    Flowable,
    Frame,
    KeepInFrame,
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
from reports_universal import royal as R
from reports_universal import viz as V
from reports_universal.engine import money as inr  # JRN-282: the book follows the view's money scale
from services import clock
from services.elite.style import FONTS, PALETTE, register_fonts
from services.pdf import fmt_date

SYM = "EliteSym"  # ✓ ◆ (Noto has no dingbats)
TICK = f"<font name='{SYM}'>✓</font>"
SANS, SANS_B, SERIF_B = FONTS["sans"], FONTS["sans_b"], FONTS["serif_b"]
NAVY, GOLD, IVORY, INK = PALETTE["navy"], PALETTE["gold"], PALETTE["ivory"], PALETTE["ink"]
MUTED = PALETTE.get("muted", INK)
H1 = ParagraphStyle(
    "h1", fontName=SERIF_B, fontSize=17, leading=21, textColor=NAVY, spaceAfter=6, keepWithNext=1, leftIndent=19
)
H2 = ParagraphStyle(
    "h2", fontName=SANS_B, fontSize=10.5, leading=14, textColor=NAVY, spaceBefore=8, spaceAfter=4, keepWithNext=1
)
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
                               PageTemplate("divider", [Frame(36, 48, A4[0] - 72, A4[1] - 106, id="d")],
                                            onPage=self._divider, pagesize=A4),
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
        _royal_frame(c, w, h)
        cx = w / 2
        if m.get("logo"):
            c.drawImage(
                ImageReader(io.BytesIO(m["logo"])), cx - 40, h - 270, 80, 80, mask="auto", preserveAspectRatio=True
            )
        else:
            R.diamond(c, cx, h - 230, 34, R.MEASURE["agreement"])
        c.setFillColor(GOLD)
        c.setFont(SANS_B, 9)
        c.drawCentredString(cx, h - 300, (m.get("legal_name") or m["company"]).upper())
        c.setFillColor(IVORY)
        c.setFont(SERIF_B, 30)
        c.drawCentredString(cx, h - 340, m["title"])
        c.setStrokeColor(GOLD)
        c.line(cx - 60, h - 356, cx + 60, h - 356)
        c.setFont(SANS, 9)
        c.setFillColor(V.CHAMPAGNE)
        for i, line in enumerate(_lines(m["scope"], 90)):
            c.drawCentredString(cx, h - 380 - i * 13, line)
        c.setFillColor(IVORY)
        c.setFont(SANS, 8.5)
        if m.get("address"):
            c.drawCentredString(cx, 130, m["address"])
        txt = f"As of {m['as_of']} · {m['code']} · verify {m['verify']} · Ties to ledger "
        c.drawCentredString(cx - 5, 90, txt)
        c.setFont(SYM, 8.5)
        c.drawString(cx - 5 + c.stringWidth(txt, SANS, 8.5) / 2, 90, "✓")

    def _divider(self, c, doc):
        """Section divider: navy page, gold faceted diamond, the section title (drawn by the story), page furniture."""
        m, (w, h) = self.meta, A4
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(0, 0, w, h, stroke=0, fill=1)
        _royal_frame(c, w, h)
        R.diamond(c, w / 2, h - 280, 30, R.MEASURE["agreement"])
        c.setFont(SANS_B, 8)
        c.setFillColor(GOLD)
        c.drawString(36, h - 40, m.get("legal_name") or m["company"])
        c.setFont(SANS, 7)
        c.drawRightString(w - 36, h - 40, f"{m['title']} · as of {m['as_of']}")
        foot = f"{m['code']} · verify {m['verify']} · Ties to ledger "
        c.drawString(36, 34, foot)
        c.setFont(SYM, 7)
        c.drawString(36 + c.stringWidth(foot, SANS, 7), 34, "✓")
        c.setFont(SANS, 7)
        c.drawRightString(w - 36, 34, f"Page {doc.page} of {m.get('pages') or '…'}")
        c.restoreState()

    def _hf(self, c, doc):
        m, (w, h) = self.meta, c._pagesize
        c.saveState()
        R.page_wash(c, w, h)  # 3R-E: the luminous page and one large carved-in frosted card behind the content
        R.frost_card(c, 24, 40, w - 48, h - 102, r=18)
        c.setStrokeColor(GOLD)
        c.setLineWidth(0.4)
        c.line(36, h - 40, w - 36, h - 40)
        c.line(36, 38, w - 36, 38)
        c.setFont(SANS_B, 8)
        c.setFillColor(NAVY)
        c.drawString(36, h - 32, m.get("legal_name") or m["company"])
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


def _royal_frame(c, w, h):
    """Cover / divider: a still light streak and a three-colour frame on the navy page (REQ-648)."""
    R.streak(c, R._rr_into(24, 24, w - 48, h - 48, 18), 24, 24, w - 48, h - 48, 0.06)
    R._ring(c, R._rr_into(24, 24, w - 48, h - 48, 18), R._rr_into(25.6, 25.6, w - 51.2, h - 51.2, 16.4), 24, 24,
            w - 48, h - 48, R.TRIO["order"])  # fmt: skip


class RoyalTable(Table):
    """REQ-638 + 3R-E: rounded, a glossy header band in the section colour, soft zebra rows; the box is carved in
    with a still streak and a three-colour border. Splits keep the class (platypus rebuilds with __class__)."""

    base = R.MEASURE["order"]
    head = True

    def draw(self):
        super().draw()
        c, w, h = self.canv, self._width, self._height
        if self.head and len(self._rowpositions) > 1:
            hy = self._rowpositions[1] - self._rowpositions[-1]
            c.saveState()
            c.clipPath(R._rr(c, 0, 0, w, h, 8), stroke=0, fill=0)
            c.setFillColor(colors.white)
            c.setFillAlpha(0.13)
            c.rect(0, hy + (h - hy) * 0.6, w, (h - hy) * 0.4, stroke=0, fill=1)
            c.restoreState()
        R.royal_box(c, 0, 0, w, h, 8, R.trio_for(self.base), ray=0.08, depth=0.08)


TEXT_COLS = {"Customer", "Flat", "Booking", "Tower", "Project", "Bank", "Account", "Date", "Method", "Share", "Stage",
             "Receipt no.", "Invoice / P5 receipt", "Status", "Check", "Type", "Source", "Bill no."}  # fmt: skip


def royal_style(size, pad, card=False, head=True, cols=()):
    band = R.dark(RoyalTable.base, 0.22)
    st = [("FONT", (0, 0), (-1, 0), SANS_B, size), ("FONT", (0, 1), (-1, -1), SANS, size),
          ("ALIGN", (0 if card else 1, 0), (-1, -1), "RIGHT"),
          ("TOPPADDING", (0, 0), (-1, -1), pad + 1), ("BOTTOMPADDING", (0, 0), (-1, -1), pad + 1),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("ROWBACKGROUNDS", (0, 1 if head else 0), (-1, -1), [colors.white, R.light(RoyalTable.base, 0.93)]),
          ("ROUNDEDCORNERS", [8, 8, 8, 8])]  # fmt: skip
    st += [("ALIGN", (i, 0), (i, -1), "LEFT") for i, h in enumerate(cols) if i and h in TEXT_COLS]
    if head:
        st += [("BACKGROUND", (0, 0), (-1, 0), band), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    return TableStyle(st)


def _lines(s, n):
    out, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur] if cur else out or [""]


def _tbl(head, rows, widths=None, money=(), size=7.4, pad=2.2):
    data = [head] + [[inr(v) if i in money and isinstance(v, int) else v if isinstance(v, Flowable) else ("—" if v in (None, "") else str(v))
                      for i, v in enumerate(r)] for r in rows]  # fmt: skip
    card = len(rows) == 1 and widths is None  # one-row figure card: equal columns across the page, all right-aligned
    if card:
        widths = [480 / len(head)] * len(head)
    t = RoyalTable(data, colWidths=widths, repeatRows=1, hAlign="LEFT" if card else "CENTER")
    t.setStyle(royal_style(size, pad, card, cols=head))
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
    t = RoyalTable(cells, colWidths=[130] * 4)
    t.head = False
    t.setStyle(royal_style(8, 5, head=False))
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

CUST_W = [60, 88, 50, 51, 51, 50, 50, 51, 46, 26]


def _crow(r):
    return [r["booking_number"], (r["customer_name"] or "")[:20], f"{r['tower']} {r['flat']}", r["total_deal_value"], r["bills_raised"],
            r["cash_received"], r["account_received"], r["total_due"], r["advance_total"], r.get("days_overdue") or 0]  # fmt: skip


DIVIDERS = {
    "exec": "Where the company stands today — the figures that matter, at a glance.",
    "collections": "Money received by month and method, what is still due and how old it is.",
    "towers": "Each project and tower side by side, from flats to balance due.",
    "customers": "One page per customer: flat, plan, bills, receipts and balance by share.",
    "checks": "Every figure in this book read twice, independently — and the words it uses.",
}
DIVH = ParagraphStyle("h1", fontName=SERIF_B, fontSize=30, leading=36, textColor=IVORY, alignment=1)
DIVS = ParagraphStyle("ds", fontName=SANS, fontSize=10, leading=15, textColor=V.CHAMPAGNE, alignment=1)
KICK = ParagraphStyle(
    "k", fontName=SERIF_B, fontSize=17, leading=21, textColor=NAVY, spaceAfter=4, keepWithNext=1, leftIndent=19
)
CARD = ParagraphStyle("card", fontName=SANS, fontSize=8, leading=11, textColor=INK)


def _cards(k: list[dict], trends: dict) -> Table:
    cells = []
    for x in k:
        chip, up = None, None
        if x.get("prev") is not None:
            d = x["change"]
            arrow = "▲" if d > 0 else "▼" if d < 0 else "="
            amt = V.short(abs(d)) if x["kind"] == "money" else f"{abs(d):,}"
            chip = f"{arrow} {amt} ({abs(x['change_pct'])} %) vs {x['vs']}"
            up = None if d == 0 else (d > 0) != (x["key"] in ("total_due", "overdue_amount"))
        cells.append(V.KpiCard(x["label"], _kv(x), chip, up, trends.get(x["key"]), tone=V.TONE.get(x["key"]),
                               measure=V.MEASURE_OF.get(x["key"], "navy")))  # fmt: skip
    rows = [cells[i : i + 4] + [""] * (4 - len(cells[i : i + 4])) for i in range(0, len(cells), 4)]
    t = Table(rows, colWidths=[131] * 4, rowHeights=[72] * len(rows), hAlign="LEFT")
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))  # fmt: skip
    return t


def _side(a, b, wa=262, wb=261) -> Table:
    t = Table([[a, b]], colWidths=[wa, wb], hAlign="LEFT")
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))  # fmt: skip
    return t


def _heat(heat: list[dict]) -> Table:
    labels = list(E.BAND_LABEL.values())
    hi = max((h[b] for h in heat for b in labels), default=0)
    t = _tbl(["Tower", *labels, "Total"], [[h["tower"], *(h[b] for b in labels), sum(h[b] for b in labels)] for h in heat],
             widths=[123, 80, 80, 80, 80, 80], money=(1, 2, 3, 4, 5))  # fmt: skip
    st = []
    for r, h in enumerate(heat, 1):
        for c, b in enumerate(labels, 1):
            st.append(("BACKGROUND", (c, r), (c, r), V.heat_color(h[b], hi)))
    t.setStyle(TableStyle(st + [("FONT", (5, 1), (5, -1), SANS_B, 7.4)]))
    return t


def ind(n) -> str:
    """Indian digit grouping for counts and areas: 28,800 · 1,23,456."""
    s = f"{int(n or 0)}"
    head, tail = s[:-3], s[-3:]
    while len(head) > 2:
        tail = f"{head[-2:]},{tail}"
        head = head[:-2]
    return f"{head},{tail}" if head else tail


SMALL = ParagraphStyle("sm", fontName=SANS, fontSize=7, leading=8.4, textColor=INK)


def _ini(name: str) -> str:
    """Project short code from its initials (Shree Ganesh Heights → SGH)."""
    w = [x for x in (name or "").split() if x[:1].isalpha()]
    return "".join(x[0].upper() for x in w)[:5] if len(w) > 1 else (name or "")[:12]


def phone(p) -> str:
    """+91 98350 11221"""
    d = "".join(c for c in str(p or "") if c.isdigit())
    if len(d) == 12 and d.startswith("91"):
        d = d[2:]
    return f"+91 {d[:5]} {d[5:]}" if len(d) == 10 else (p or "no phone")


def _doc_label(g: dict) -> str:
    """'Allotment letter' + number, never 'Allotment letter Allotment'."""
    name, num = g.get("type_name") or "Document", (g.get("number") or "").strip()
    same = not num or num.lower() in name.lower() or name.lower().startswith(num.lower())
    return name if same else f"{name} {num}"


def _customer(r: dict, det: dict) -> list:
    """REQ-499: header card, three totals as hero figures, plan stages, receipts, ageing bar, share donut, loan line."""
    fam = r.get("customer_type") == "Family"
    head = Paragraph(
        f"<font name='{SERIF_B}' size=15 color='#14213D'>{r['customer_name']}</font>"
        f"  <font size=7.5 color='{'#B8964E' if fam else '#0F6B4F'}'><b>{'FAMILY' if fam else 'REGULAR'}</b></font><br/>"
        f"<font size=8 color='#6B6F7A'>{r['booking_number']} · {phone(r.get('phone'))}</font>",
        CARD,
    )
    carpet = f"{det['carpet_sqft']:,} sq ft" if det.get("carpet_sqft") else "—"
    tw = r["tower"] if str(r["tower"]).startswith("Tower") else f"Tower {r['tower']}"
    facts = Paragraph(
        f"<b>{r.get('project') or '—'}</b> · {tw} · Floor {det.get('floor') or '—'} · Flat {r['flat']}"
        f" · {det.get('type') or '—'} · Carpet {carpet}",
        CARD,
    )
    card = RoyalTable([[head], [facts]], colWidths=[523])
    card.head = False
    card.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), R.light(R.MEASURE["order"], 0.95)),
                              ("ROUNDEDCORNERS", [8, 8, 8, 8]), ("LEFTPADDING", (0, 0), (-1, -1), 9),
                              ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))  # fmt: skip
    heroes = Table([[V.hero("Total deal value", V.short(r["total_deal_value"]), "", 170, 46, 22),
                     V.hero("Total agreement value", V.short(r["total_agreement_value"]), "", 170, 46, 22),
                     V.hero("Total P5 mode", V.short(r["total_p5"]), "", 170, 46, 22)]], colWidths=[175, 175, 173])  # fmt: skip
    status = Paragraph(
        f"<b>Balance due</b> {inr(r['total_due'])} · <b>Advance</b> {inr(r['advance_total'])} · "
        f"<b>Overdue</b> {r.get('days_overdue') or 0} days · <b>Next due</b> "
        f"{fmt_date(r['next_due_date']) if r.get('next_due_date') else '—'}<br/>"
        f"<b>Home loan</b> {inr(det.get('home_loan') or 0) if det.get('home_loan') else 'none received'} · "
        f"<b>Follow-up</b> {r.get('final_status') or '—'} · <b>Last payment</b> "
        f"{fmt_date(r['last_payment']) if r.get('last_payment') else '—'}",
        CARD,
    )
    viz = _side(V.mini_donut(r.get("cash_dues") or 0, r.get("account_dues") or 0, "P5 mode", "Account",
                             "Balance by share"),
                V.band_bar([(E.BAND_LABEL[b].replace(" days", ""), r.get(b) or 0) for b in E.BANDS], "Ageing of the balance"))  # fmt: skip
    st = [card, Spacer(1, 8), heroes, Spacer(1, 4), status, Spacer(1, 8), viz, Spacer(1, 6)]
    stages = det.get("stages") or []
    n = len(stages) + len(det.get("receipts") or [])
    fs, pd = (6.8, 1.3) if n <= 29 else (6.0, 0.55)  # fit the page: one customer, one page
    if stages and n <= 16:
        st += [V.stage_bars(stages), Spacer(1, 4)]
    st.append(Paragraph(f"Payment plan · {len(stages)} stage{'s' if len(stages) != 1 else ''} billed", H2))
    st.append(_tbl(["Stage", "%", "Billed", "Received", "Waived", "Due", "Bill date", "Due date", "Bill no."],
                   [[s["stage"][:26], f"{s['pct']:g}" if s.get("pct") is not None else "—", s["billed"], s["received"],
                     s.get("waived") or "—", s["due"],
                     fmt_date(s["bill_date"]) if s.get("bill_date") else "—", fmt_date(s["due_date"]) if s.get("due_date") else "—",
                     s.get("bill_no")] for s in stages] or [["No bill raised yet", "", "", "", "", "", "", "", ""]],
                   widths=[104, 26, 62, 62, 50, 58, 52, 52, 57], money=(2, 3, 4, 5), size=fs, pad=pd))  # fmt: skip
    rec = det.get("receipts") or []
    nw = sum(1 for p in rec if p.get("waiver"))
    st.append(
        Paragraph(
            f"Receipts · {len(rec) - nw}" + (f" · credit notes · {nw} (waived, not money received)" if nw else ""), H2
        )
    )
    st.append(_tbl(["Date", "Method", "Share", "Amount", "Receipt no.", "Invoice / P5 receipt", "Status"],
                   [[fmt_date(p["date"]) if p.get("date") else "—", p["method"], p["share"], p["amount"], p.get("receipt"),
                     p.get("document"), p.get("status") or "—"] for p in rec] or [["No receipt yet", "", "", "", "", "", ""]],
                   widths=[58, 70, 56, 78, 90, 100, 71], money=(3,), size=fs, pad=pd))  # fmt: skip
    docs = det.get("documents") or []
    st.append(Paragraph(f"Documents issued · {len(docs)}", H2))
    st.append(Paragraph(" · ".join(f"{_doc_label(g)} "
                                   f"({fmt_date(clock.day_of(g['generated_at'])) if g.get('generated_at') else '—'})" for g in docs[-8:])
                        or "No document issued yet.", CARD))  # fmt: skip
    return st


def _bars_l(cats, series, names, w=523, h=190):
    """Stacked monthly bars with the stack total written on top and a swatch legend."""
    d = Drawing(w, h)
    b = VerticalBarChart()
    b.x, b.y, b.width, b.height = 46, 34, w - 56, h - 70
    b.data = series or [[0]]
    b.categoryAxis.categoryNames = cats or [""]
    b.categoryAxis.labels.fontName = b.valueAxis.labels.fontName = SANS
    b.categoryAxis.labels.fontSize = b.valueAxis.labels.fontSize = 6
    b.valueAxis.labelTextFormat = V.short
    b.valueAxis.strokeColor = b.categoryAxis.strokeColor = GOLD
    b.categoryAxis.style = "stacked"
    for i in range(len(series)):
        b.bars[i].fillColor = [NAVY, V.EMERALD, GOLD][i % 3]
        b.bars[i].strokeColor = None
    d.add(b)
    tots = [sum(s[j] for s in series) for j in range(len(cats))]
    b.valueAxis.valueMin = 0
    hi = max(tots, default=0) * 1.15 or 1  # zero data (a fresh company): no months → an empty, valid chart
    b.valueAxis.valueMax = hi
    step = b.width / max(len(cats), 1)
    for j, tv in enumerate(tots):
        d.add(String(b.x + step * (j + 0.5), b.y + b.height * tv / hi + 3, V.short(tv), fontName=SANS_B, fontSize=5.8,
                     fillColor=NAVY, textAnchor="middle"))  # fmt: skip
    for i, n in enumerate(names):
        d.add(Rect(46 + i * 96, h - 14, 8, 8, fillColor=[NAVY, V.EMERALD, GOLD][i % 3], strokeColor=None))
        d.add(String(58 + i * 96, h - 13, f"{n} {V.short(sum(series[i]))}", fontName=SANS, fontSize=7, fillColor=INK))
    return d


def story(b: dict, keys: list[str], progress=None) -> list:
    register_fonts()
    S, st = b["sections"], [NextPageTemplate("portrait"), PageBreak()]
    names = dict(E.SECTIONS)
    if "contents" in keys:
        toc = TableOfContents()
        toc.levelStyles = [ParagraphStyle("t", fontName=SANS, fontSize=10, leading=19, textColor=NAVY)]
        st += [Paragraph("Contents", ParagraphStyle("c", parent=KICK, fontSize=22, leading=28, spaceAfter=14)),
               V.Rule5(gem=24), toc]  # fmt: skip

    def head(k, land=False):
        if k in DIVIDERS:
            return [NextPageTemplate("divider"), PageBreak(), Spacer(1, 250), Paragraph(names[k], DIVH), Spacer(1, 10),
                    Paragraph(DIVIDERS[k], DIVS), NextPageTemplate("landscape" if land else "portrait"), PageBreak(),
                    Paragraph(names[k], KICK), V.Rule5(gem=13)]  # fmt: skip
        return [CondPageBreak(320), Spacer(1, 16), Paragraph(names[k], H1), V.Rule5()]

    def ins(lst):
        return [Paragraph(f"<font name='{SYM}' color='#B8954A'>◆</font>  {s}", INS) for s in lst]

    MON = (3, 4, 5, 6, 7, 8)
    sec = [k for k in keys if k in S] + (["checks"] if "checks" in keys else [])
    for k in sec:
        x = S.get(k)
        if k == "exec":
            ln = x["lines"]["All"]
            rate = ln["received"] * 100 / ln["bills_raised"] if ln["bills_raised"] else 0
            st += (
                head(k)
                + [
                    V.hero(
                        "Received from customers",
                        V.short(ln["received"]),
                        f"of {V.short(ln['bills_raised'])} billed · deal value {V.short(ln['total_deal_value'])} · "
                        f"balance due {V.short(ln['total_due'])}",
                    ),
                    Spacer(1, 6),
                ]
                + ins(x["insights"])
                + [
                    Spacer(1, 10),
                    _cards(x["kpis"], x.get("trend") or {}),
                    Spacer(1, 4),
                    _side(
                        V.ring(
                            rate,
                            "Collection rate",
                            f"Received {V.short(ln['received'])}\nBilled {V.short(ln['bills_raised'])}\n"
                            f"Balance due {V.short(ln['total_due'])}",
                        ),
                        V.donut(
                            [(n, x["lines"][n]["total_deal_value"]) for n in ("Regular", "Family")],
                            V.short(ln["total_deal_value"]),
                            "deal value",
                            {"Regular": NAVY, "Family": GOLD},
                            261,
                            120,
                            money=True,
                        ),
                    ),
                    Paragraph("Regular / Family / All", H2),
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
                    ),
                ]
            )
        elif k == "money":
            src = [
                (s["source"].replace("Customers · ", "Customers ").replace(" (self)", " self"), s["value"])
                for s in x["sources"]
            ]
            st += head(k) + [V.hero("Money from all sources", V.short(x["total"]), "customers, family and the bank project loan, combined"),
                             Spacer(1, 4)] + ins(x["insights"]) + [Spacer(1, 6), V.waterfall(src, "Money from all sources"),
                _tbl(["Source", "Amount", "Share"], [[n, v, f"{v * 100 / (x['total'] or 1):.1f} %"] for n, v in src]
                     + [["Money from all sources", x["total"], "100 %"]], widths=[240, 160, 80], money=(1,))]  # fmt: skip
        elif k == "loan":
            sanc = sum(l["sanction"] for l in x["loans"])
            dis = sum(d["amount"] for d in x["disbursements"])
            st += head(k) + [V.hero("Project loan disbursed", V.short(dis), f"of {V.short(sanc)} sanctioned across {len(x['loans'])} loan(s)"),
                _tbl(["Bank", "Account", "Sanction", "Rate %"],
                     [[l["bank"], l["account_no"], l["sanction"], l["rate"]] for l in x["loans"]], money=(2,)),
                Paragraph("Disbursements", H2),
                _tbl(["Date", "Tower", "Amount"], [[fmt_date(d["date"]), d["tower"], d["amount"]] for d in x["disbursements"]],
                     money=(2,))]  # fmt: skip
        elif k == "inventory":
            tot = sum(d["count"] for d in x["donut"])
            sold = sum(d["count"] for d in x["donut"] if d["status"] in ("Booked", "Family"))
            st += head(k) + [V.hero("Flats sold", f"{sold:,} of {tot:,}", f"area sold {x['area_sold']:,} sq ft · realised "
                             f"{inr(x['rate_per_sqft'])} per sq ft · unsold stock {V.short(x['unsold_value'])}"),
                V.donut([(d["status"], d["count"]) for d in x["donut"]], f"{tot:,}", "flats", V.STATUS),
                Paragraph("Flat-type mix", H2),
                _tbl(["Type", "Flats", "Sold", "Left", "Sold %"], [[r["type"], r["flats"], r["sold"], r["flats"] - r["sold"],
                      f"{r['sold'] * 100 / (r['flats'] or 1):.0f} %"] for r in x["bhk"]], widths=[120, 80, 80, 80, 80]),
                Paragraph("Stacking plan · floor × flat", H2)]  # fmt: skip
            for g in x["grid"]:
                st += [V.stack_grid(g["tower"], g["flats"]), Spacer(1, 8)]
        elif k == "collections":
            ms = x["months"][-12:]
            st += head(k) + [V.hero("Received in the last 12 months", V.short(sum((m.get("P5 mode") or 0) + (m.get("Account") or 0)
                             + (m.get("Home loan") or 0) for m in ms)), f"{x['pending_cheques']} cheque(s) pending clearance"),
                _bars_l([m["month"] for m in ms], [[m[n] for m in ms] for n in ("P5 mode", "Account", "Home loan")],
                        ["P5 mode", "Account", "Home loan"]),
                _side(_tbl(["Method", "Receipts", "Amount"], [[m["method"], m["count"], m["amount"]] for m in x["methods"]],
                           widths=[90, 60, 100], money=(2,)),
                      V.donut([(m["method"], m["amount"]) for m in x["methods"]], str(sum(m["count"] for m in x["methods"])),
                              "receipts", None, 261, 130, money=True))]  # fmt: skip
        elif k == "dues":
            due = sum(r["total_due"] for r in x["top"])
            st += head(k) + [V.hero("Balance due · top 20", V.short(due), "ageing by tower below — darker cells are larger amounts"),
                Paragraph("Ageing heat-map · tower × band", H2), _heat(x["heat"]),
                Spacer(1, 8), V.hbars([(f"{r['customer_name']} · {r['tower']} {r['flat']}", r["total_due"]) for r in x["top"]],
                                      title="Top 20 balances due"),
                Paragraph("Top 20 balances due", H2), _tbl(CUST_HEAD, [_crow(r) for r in x["top"]], widths=CUST_W, money=MON)]  # fmt: skip
        elif k == "advances":
            adv = sum(r["advance_total"] for r in x["advances"])
            st += head(k) + [V.hero("Advances held", V.short(adv), f"{len(x['advances'])} customer(s) paid ahead · "
                             f"{len(x['refunds'])} refund(s) owed"),
                _tbl(CUST_HEAD, [_crow(r) for r in x["advances"][:200]], widths=CUST_W, money=MON), Paragraph("Refunds owed", H2),
                _tbl(["Booking", "Customer", "Owed"], [[r["booking_number"], r["customer_name"], r["owed"]] for r in x["refunds"]],
                     money=(2,))]  # fmt: skip
        elif k == "towers":
            rows = x["rows"]
            st += head(k, land=True) + [V.hero("Balance due · all towers", V.short(x["total"]["total_due"]),
                                               f"{len(rows)} tower(s) · {sum(t['flats'] or 0 for t in rows):,} flats", 770),
                _tbl(["Project", "Tower", "Flats", "Regular", "Family", "Left", "Area sqft", "Deal value", "Bills raised",
                      "P5 recd", "Account (self)", "Home loan", "Balance due", "Advance"],
                     [[Paragraph(t["project"] or "All projects", SMALL), t["tower"] if t["project"] else "All towers", ind(t["flats"]),
                       ind(t["sold_regular"]), ind(t["sold_family"]), ind(t["remaining"]), ind(t["area_sqft"]),
                       t["total_deal_value"], t["bills_raised"], t["cash_received"], t["account_self"], t["home_loan"],
                       t["total_due"], t["advance_total"]] for t in rows + [x["total"]]],
                     widths=[104, 50, 30, 38, 36, 28, 46, *[62.6] * 7], money=(7, 8, 9, 10, 11, 12, 13)),
                Spacer(1, 12),
                _side(V.hbars([(f"{_ini(t['project'])} · {t['tower']}", t["total_due"]) for t in sorted(rows, key=lambda t: -t["total_due"])[:24]],
                              380, title="Balance due by tower"),
                      V.hbars([(f"{_ini(t['project'])} · {t['tower']}", (t["cash_received"] or 0) + (t["account_self"] or 0) + (t["home_loan"] or 0))
                               for t in sorted(rows, key=lambda t: -t["total_deal_value"])[:24]], 380, title="Received by tower"), 385, 385)]  # fmt: skip
            if x["collapsed"]:
                st.append(Paragraph(x["collapsed"], BODY))
            st += [NextPageTemplate("portrait")]
        elif k == "customers":
            st += head(k)
            det = b.get("detail") or {}
            first = True
            for label, rows in (("Regular customers", x["regular"]), ("Family customers", x["family"])):
                if not rows:
                    continue
                for i, r in enumerate(rows):
                    d = det.get(r["booking_id"]) or {}
                    body = _customer(r, d)
                    if (
                        len(d.get("stages") or []) + len(d.get("receipts") or []) <= 45
                    ):  # V2: one customer, one full page
                        body = [KeepInFrame(523, 728, body, mode="shrink")]
                    st += ([] if first else [PageBreak()]) + body
                    first = False
                    if progress and i % 50 == 0:
                        progress(i, len(rows))
            st += [CondPageBreak(160), Spacer(1, 16), Paragraph("Customers · totals", H1), V.Rule5(),
                   _tbl(["", "Bookings", "Deal value", "Bills raised", "Received", "Balance due", "Advance"],
                        [[n, v["units"], v["total_deal_value"], v["bills_raised"], v["received"], v["total_due"], v["advance_total"]]
                         for n, v in x["lines"].items()], money=(2, 3, 4, 5, 6))]  # fmt: skip
        elif k == "checks":
            ok = sum(1 for c in b["ties"] if c["ok"])
            st += head(k) + [V.hero("Checks passing", f"{ok} of {len(b['ties'])}", "each figure compared with an independent read"),
                _tbl(["Check", "Figure", "Compared with", "Result"],
                     [[c["check"], _fig(c["a"]), _fig(c["b"]), Paragraph(TICK + " ties" if c["ok"] else
                       f"<font name='{SYM}'>✗</font> differs", BODY)] for c in b["ties"]], widths=[230, 110, 110, 60])]  # fmt: skip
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
    return st


def _fig(v):
    """V1: a check's figure is money (paise → ₹) or a yes / no — never a raw integer or a Python object."""
    if isinstance(v, bool):
        return "yes" if v else "no"
    return inr(v) if isinstance(v, int) else str(v)


def pdf(b: dict, keys: list[str], meta: dict, progress=None) -> bytes:
    """Two passes: the first counts pages (and fills the contents), the second prints 'page x of y'."""
    register_fonts()  # lazy + ship-safe (never at import)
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
            ws.sheet_properties.tabColor = TABS[len(wb.worksheets) % len(TABS)]  # 3R: the five-colour tabs
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = f"A1:{chr(64 + len(head))}{len(rows) + 2}"
        tone = ws.sheet_properties.tabColor.rgb[-6:]  # 3R-E: the sheet's section colour drives its bands
        ws.append([_cell(ws, h, head=True, tone=tone) for h in head])
        for n, r in enumerate(rows):
            ws.append(
                [
                    _cell(
                        ws,
                        v,
                        fmt=money if i in mcols else None,
                        link=(base_url + f"/bookings/{r[-1]}" if i == link_col else None),
                        zebra=tone if n % 2 else None,
                    )
                    for i, v in enumerate(r[:-1] if link_col is not None else r)
                ]
            )
        if totals and mcols and rows:
            ws.append(
                [_cell(ws, "Total", bold=True, total=tone)]
                + [
                    _cell(ws, sum((r[i] or 0) for r in rows), fmt=money, bold=True, total=tone)
                    if i in mcols
                    else _cell(ws, None, total=tone)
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


TABS = ("2F6FE4", "1FB5C9", "2FA865", "8A63D2", "E0475B")
HEAD_FILL = GradientFill(type="linear", degree=90, stop=("1B2D55", "14213D"))  # 3R header gloss; prints as dark grey


def _mixhex(h: str, other: str, t: float) -> str:
    a, b = (int(h[i : i + 2], 16) for i in (0, 2, 4)), (int(other[i : i + 2], 16) for i in (0, 2, 4))
    return "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def _bands(tone: str):
    """3R-E Excel: a glossy header band in the section colour (darkened for white text ≥ 4.5:1), a soft zebra tint
    and a colour-coded total row. Cached per colour."""
    if tone not in _BANDS:
        deep = _mixhex(tone, "000000", 0.42)
        _BANDS[tone] = (GradientFill(type="linear", degree=90, stop=(_mixhex(deep, "FFFFFF", 0.12), deep)),
                        PatternFill("solid", fgColor=_mixhex(tone, "FFFFFF", 0.92)),
                        PatternFill("solid", fgColor=_mixhex(tone, "FFFFFF", 0.78)),
                        Font(bold=True, color=_mixhex(tone, "000000", 0.55)))  # fmt: skip
    return _BANDS[tone]


_BANDS: dict = {}


def _cell(ws, v, fmt=None, bold=False, link=None, head=False, tone=None, zebra=None, total=None):
    from openpyxl.cell import WriteOnlyCell

    c = WriteOnlyCell(ws, value=v)
    if head:
        c.fill = _bands(tone)[0] if tone else HEAD_FILL
        c.font = Font(bold=True, color="FFFFFF")
    if zebra:
        c.fill = _bands(zebra)[1]
    if fmt:
        c.number_format = fmt
    if bold:
        c.font = Font(bold=True)
    if total:
        c.fill, c.font = _bands(total)[2], _bands(total)[3]
    if link:
        c.hyperlink = link
        c.font = Font(color="1F4E79", underline="single")
    return c
