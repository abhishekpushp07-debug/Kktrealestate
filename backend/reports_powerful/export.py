"""A1-d: Royal PDF and Excel for the five Financial reports, built from the same JSON the screen shows."""

import io
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Flowable, Paragraph, SimpleDocTemplate, Spacer

from reports_universal import royal as R
from reports_universal.book import SANS, SANS_B, SERIF_B, SYM, _tbl
from services.elite.style import register_fonts
from services.pdf import inr

COUNT = {"receipts", "invoices", "gaps", "debtors", "n", "in_hand_n", "bounced_n", "d90_n", "refunds_n"}
CUBES = {
    "FIN-1": [("deal", "Total deal"), ("billed", "Bills raised"), ("received", "Received"), ("due", "Balance due"),
              ("notbilled", "Not yet billed"), ("advance", "Advance"), ("refunds_owed", "Refunds owed"),
              ("account", "Account"), ("p5", "P5"), ("loan", "Home-loan money")],
    "FIN-2": [("collected", "Collected"), ("prev", "Last period"), ("receipts", "Receipts"), ("avg", "Average receipt"),
              ("in_hand", "Cheques in hand"), ("bounced", "Bounced"), ("loan", "Home-loan money"), ("cash", "P5")],
    "FIN-3": [("due", "Total due"), ("overdue", "Overdue"), ("d90", "Over 90 days"), ("not_due", "Not yet due"),
              ("debtors", "Debtors")],
    "FIN-4": [("gst", "GST billed"), ("taxable", "Taxable value"), ("cgst", "CGST"), ("sgst", "SGST"),
              ("total", "Invoice total"), ("invoices", "Invoices"), ("gaps", "Series gaps")],
    "FIN-5": [("billed", "Billed, unpaid"), ("expected", "Expected"), ("now", "Past due"), ("next3", "Next 3 months"),
              ("next12", "Next 12 months"), ("unscheduled", "Not yet scheduled")],
}  # fmt: skip
M, T, N = "m", "t", "n"
TABLES = {
    "FIN-1": [("Projects", "projects", [("project", "Project", T), ("n", "Bookings", N), ("deal", "Total deal", M),
                                          ("billed", "Bills raised", M), ("received", "Received", M), ("due", "Balance due", M),
                                          ("notbilled", "Not yet billed", M)]),
              ("Towers", "towers", [("project", "Project", T), ("tower", "Tower", T), ("n", "Bookings", N),
                                     ("billed", "Bills raised", M), ("received", "Received", M), ("due", "Balance due", M)]),
              ("Top dues", "top_due", [("customer", "Customer", T), ("flat", "Flat", T), ("booking", "Booking", T),
                                       ("billed", "Bills raised", M), ("received", "Received", M), ("due", "Balance due", M)]),
              ("Months", "months", [("m", "Month", T), ("billed", "Billed", M), ("paid", "Paid", M)])],
    "FIN-2": [("Day book", "days", [("day", "Date", T), ("n", "Receipts", N), ("amount", "Collected", M)]),
              ("Modes", "modes", [("mode", "Method", T), ("n", "Receipts", N), ("amount", "Collected", M)]),
              ("Banks", "banks", [("bank", "Bank", T), ("mode", "Method", T), ("n", "Receipts", N),
                                  ("amount", "Collected", M), ("in_hand", "In hand", M)]),
              ("Receipts", "receipts", [("receipt", "Receipt no.", T), ("day", "Date", T), ("customer", "Customer", T),
                                        ("flat", "Flat", T), ("mode", "Method", T), ("bank", "Bank", T),
                                        ("status", "Status", T), ("amount", "Amount", M)])],
    "FIN-3": [("Ageing", "bands", [("band", "Band", T), ("n", "Bookings", N), ("amount", "Amount", M)]),
              ("Debtors", "debtors", [("customer", "Customer", T), ("flat", "Flat", T), ("booking", "Booking", T),
                                      ("due", "Due", M), ("overdue", "Overdue", M), ("d90", "90+ days", M),
                                      ("oldest_bill", "Bill no.", T)]),
              ("Customers", "customers", [("customer", "Customer", T), ("bookings", "Bookings", N), ("due", "Due", M),
                                          ("overdue", "Overdue", M), ("d90", "90+ days", M)]),
              ("Trend", "trend", [("day", "Date", T), ("due", "Due", M), ("overdue", "Overdue", M)])],
    "FIN-4": [("Invoices", "invoices", [("number", "Invoice", T), ("day", "Date", T), ("customer", "Customer", T),
                                        ("flat", "Flat", T), ("rate", "Rate %", N), ("taxable", "Taxable", M),
                                        ("cgst", "CGST", M), ("sgst", "SGST", M), ("gst", "GST", M), ("total", "Total", M)]),
              ("Rates", "rates", [("rate", "Rate %", N), ("n", "Invoices", N), ("taxable", "Taxable", M),
                                  ("gst", "GST", M), ("total", "Total", M)]),
              ("Series check", "gaps", [("number", "Bill no.", T), ("kind", "Type", T), ("reason", "Source", T)])],
    "FIN-5": [("By month", "months", [("bucket", "Date", T), ("billed", "Billed, unpaid", M),
                                      ("expected", "Expected", M), ("total", "Total", M)]),
              ("By project", "projects", [("project", "Project", T), ("billed", "Billed, unpaid", M),
                                          ("expected", "Expected", M), ("unscheduled", "No planned date", M)]),
              ("Stages", "stages", [("stage", "Stage", T), ("n", "Bookings", N), ("date", "Date", T),
                                    ("expected", "Expected", M)])],
}  # fmt: skip
JEWELS = [R.MEASURE[k] for k in R.MEASURE]
PDF_ROWS = 400  # the PDF is a reading copy; Excel always carries every row


def _scope(out):
    per = f"{out['from_date']} to {out['to_date']}" if out.get("from_date") else f"As of {out.get('as_of') or 'today'}"
    return per + (" · Account figures" if out.get("account_only") else "")


def _cubes(code, out):
    t = out["totals"]
    return [(lbl, t[k], k in COUNT) for k, lbl in CUBES[code] if k in t]


def _fmt(v, kind):
    if kind == M:
        return inr(v or 0)
    return "—" if v in (None, "") else str(v)


class _CubeRow(Flowable):
    def __init__(self, cubes, w=523):
        super().__init__()
        self.cubes, self.w, self.per = cubes, w, 4
        self.rows = (len(cubes) + self.per - 1) // self.per
        self.height = self.rows * 62

    def wrap(self, *_):
        return self.w, self.height

    def draw(self):
        cw = (self.w - (self.per - 1) * 8) / self.per
        for i, (lbl, v, cnt) in enumerate(self.cubes):
            r, col = divmod(i, self.per)
            x, y = col * (cw + 8), self.height - (r + 1) * 62 + 4
            R.cube(
                self.canv, x, y, cw, 54, JEWELS[i % len(JEWELS)], lbl, str(v) if cnt else inr(v), fonts=(SANS, SANS_B)
            )


def _sym(s):
    for g in "▲▼→✓":
        s = s.replace(g, f'<font name="{SYM}">{g}</font>')
    return s.replace("&", "&amp;") if "<font" not in s else s


def pdf(code: str, out: dict, filters: str = "") -> bytes:
    """Two passes: the first counts the pages, so every footer can say "Page x of y" (iteration 48)."""
    register_fonts()
    pages = _pdf(code, out, filters, None)[1]
    return _pdf(code, out, filters, pages)[0]


def _pdf(code: str, out: dict, filters: str, total: int | None) -> tuple[bytes, int]:
    buf, seen = io.BytesIO(), [0]
    head = f"{code} · {out['name']}"

    def page(c, doc):
        w, h = A4
        c.saveState()
        R.page_wash(c, w, h)
        c.setFont(SERIF_B, 15)
        c.setFillColor(colors.HexColor("#0B1B3A"))
        c.drawString(36, h - 40, head)
        c.setFont(SANS, 8)
        c.drawString(36, h - 54, f"{out['question']}  ·  {_scope(out)}")
        c.drawString(36, h - 66, filters)
        foot = f"KKT Powerful Reports · {code} · " + ("Ties to ledger " if out.get("ties_ok") else "Tie-out failed ")
        c.drawString(36, 24, foot)
        c.setFont(SYM, 8)
        c.drawString(36 + c.stringWidth(foot, SANS, 8), 24, "✓" if out.get("ties_ok") else "✗")
        c.setFont(SANS, 8)
        seen[0] = doc.page
        c.drawRightString(w - 36, 24, f"Page {doc.page} of {total or '…'}")
        c.restoreState()

    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=82, bottomMargin=44,
                            title=head, author="KKT ERP")  # fmt: skip
    h2 = ParagraphStyle("h2", fontName=SANS_B, fontSize=10.5, spaceBefore=10, spaceAfter=5)
    body = ParagraphStyle("b", fontName=SANS, fontSize=8.2, leading=11)
    story = [Paragraph(_sym(filters), body), Spacer(1, 4)] if filters else []  # on the cover too, not only the header
    story += [_CubeRow(_cubes(code, out)), Spacer(1, 6), Paragraph("What this tells you", h2)]
    story += [Paragraph("• " + _sym(x), body) for x in out.get("insights") or []]
    for title, key, cols in TABLES[code]:
        rows = out.get(key) or []
        if not rows:
            continue
        story.append(
            Paragraph(
                title + (f" (first {PDF_ROWS} of {len(rows)} — every row is in Excel)" if len(rows) > PDF_ROWS else ""),
                h2,
            )
        )
        money = {i for i, c in enumerate(cols) if c[2] == M}
        data = [[r.get(k) if kind == M else _fmt(r.get(k), kind) for k, _, kind in cols] for r in rows[:PDF_ROWS]]
        story.append(_tbl([c[1] for c in cols], data, money=money, size=7))
    story.append(Paragraph("Tie-out", h2))
    story.append(_tbl(["Check", "Result"], [[x["check"], "OK" if x["ok"] else "Off"] for x in out.get("ties") or []]))
    story.append(Paragraph("Definitions", h2))
    story += [Paragraph(f"<b>{d['term']}</b> — {d['text']}", body) for d in out.get("definitions") or []]
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return buf.getvalue(), seen[0]


RUPEE = "[>=10000000]₹##\\,##\\,##\\,##0.00;[>=100000]₹##\\,##\\,##0.00;₹##,##0.00"
HEAD = PatternFill("solid", fgColor="0E8796")


def _sheet(ws, head, rows, kinds):
    ws.append(head)
    for c in ws[ws.max_row]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), HEAD
    for r in rows:
        ws.append([(v or 0) / 100 if k == M else v for v, k in zip(r, kinds, strict=True)])
        for c, k in zip(ws[ws.max_row], kinds, strict=True):
            if k == M:
                c.number_format = RUPEE
    for i, h in enumerate(head):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = max(12, min(44, len(h) + 6))


def xlsx(code: str, out: dict, filters: str = "") -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append([f"{code} · {out['name']}"])
    ws["A1"].font = Font(bold=True, size=14)
    ws.append([out["question"]])
    ws.append([_scope(out)])
    ws.append([filters])
    _sheet(ws, ["Figure", "Value"], [[lbl, v] for lbl, v, _ in _cubes(code, out)], [T, T])
    for i, (_, v, cnt) in enumerate(_cubes(code, out)):
        c = ws.cell(6 + i, 2, v if cnt else v / 100)
        c.number_format = "0" if cnt else RUPEE
    ws.append([])
    ws.append(["What this tells you"])
    for x in out.get("insights") or []:
        ws.append([x])
    ws.append([])
    ws.append(["Tie-out", "Result"])
    for x in out.get("ties") or []:
        ws.append([x["check"], "OK" if x["ok"] else "Off"])
    ws.append([])
    ws.append(["Definitions"])
    for d in out.get("definitions") or []:
        ws.append([d["term"], d["text"]])
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 46, 60
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=False, vertical="top")
    for title, key, cols in TABLES[code]:
        s = wb.create_sheet(title[:31])
        _sheet(
            s, [c[1] for c in cols], [[r.get(k) for k, _, _ in cols] for r in out.get(key) or []], [c[2] for c in cols]
        )
        s.freeze_panes = "A2"
    wb.properties.title, wb.properties.creator = f"{code} · {out['name']}", "KKT ERP"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _day(d: str) -> str:
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


CHIPS = [("projects", "Project"), ("towers", "Tower"), ("flat_types", "BHK"), ("floor_bands", "Floors"),
         ("facing", "Facing"), ("customer_type", "Customer type"), ("sales", "Sale type"), ("statuses", "Status"),
         ("modes", "Mode"), ("banks", "Bank"), ("clearing", "Clearing"), ("received_by", "Received by")]  # fmt: skip
P5_WORD = re.compile(r"p5|cash|counter", re.IGNORECASE)


def filter_line(f: dict, names: dict, p5: bool) -> str:
    """The filters the viewer applied, in plain words: "Filters: Project = Shree Ganesh Heights · Tower = A, B".
    "Filters: none (all data)" when none are set. An Account-only viewer never gets a P5 chip or value."""
    chips = []
    for k, label in CHIPS:
        vals = [names.get(v, v) for v in f.get(k) or []]
        if not p5:
            vals = [v for v in vals if not P5_WORD.search(str(v))]
        if k == "towers":
            vals = [str(v).removeprefix("Tower ").strip() for v in vals]
        if vals:
            chips.append(f"{label} = {', '.join(map(str, vals))}")
    if f.get("from_date") or f.get("to_date"):
        chips.append(
            f"Period = {_day(f.get('from_date') or f['to_date'])} – {_day(f.get('to_date') or f['from_date'])}"
        )
    if f.get("as_of"):
        chips.append(f"As of = {_day(f['as_of'])}")
    return "Filters: " + (" · ".join(chips) if chips else "none (all data)")
