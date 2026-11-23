"""R0 REQ-489: the "Elite" print style — one reusable design system for every new PDF (R1 reports reuse it).
Tokens (palette, type scale, grid), embedded subset TTF fonts (serif headings, tabular sans numerals), a vector
faceted-diamond emblem, hairline gold rules, a vector QR, tables and deterministic canvases (same data → same bytes)."""

import io

import qrcode
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen.canvas import Canvas

from services import fonts as _fonts

FONT_DIR = _fonts.font_dir()  # backend/assets/fonts (ship-safe: embedded subsets when absent)
PALETTE = {
    "ivory": HexColor("#FBF7EE"),
    "navy": HexColor("#14213D"),
    "emerald": HexColor("#0F6B4F"),
    "gold": HexColor("#B8964E"),
    "gold_soft": HexColor("#E9DDBF"),
    "ink": HexColor("#1F2430"),
    "muted": HexColor("#6B6F7A"),
    "red": HexColor("#9B1C1C"),
    "white": HexColor("#FFFFFF"),
}
TYPE = {"display": 20, "h1": 14, "h2": 10.5, "body": 8.6, "small": 7.2, "hero": 26}
FONTS = {"serif": "EliteSerif", "serif_b": "EliteSerif-Bold", "sans": "EliteSans", "sans_b": "EliteSans-Bold"}
_FILES = {
    "EliteSerif": "NotoSerif-Regular.ttf",  # Noto: carries ₹ (U+20B9)
    "EliteSerif-Bold": "NotoSerif-Bold.ttf",
    "EliteSans": "NotoSans-Regular.ttf",
    "EliteSans-Bold": "NotoSans-Bold.ttf",
}
PAGE_W, PAGE_H = A4
MARGIN = 34


def register_fonts():
    """Lazy (first PDF build) and fault-tolerant: a missing TTF falls back to its embedded subset."""
    for name, f in {**_FILES, "EliteSym": "DejaVuSans.ttf"}.items():  # EliteSym: ✓ ◆ (Noto has no dingbats)
        _fonts.register(name, f)  # reportlab embeds only the used glyphs


class Page:
    """A deterministic one-page canvas with the Elite primitives."""

    def __init__(self, title: str):
        register_fonts()
        self.buf = io.BytesIO()
        self.c = Canvas(self.buf, pagesize=A4, invariant=1, pageCompression=1)
        self.c.setTitle(title)
        self.c.setAuthor("KKT Constructions")
        self.c.setCreator("KKT ERP — Elite")
        self.c.setFillColor(PALETTE["ivory"])
        self.c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
        self.c.setStrokeColor(PALETTE["gold"])
        self.c.setLineWidth(0.6)
        self.c.rect(16, 16, PAGE_W - 32, PAGE_H - 32, stroke=1, fill=0)
        self.c.setLineWidth(0.25)
        self.c.rect(20, 20, PAGE_W - 40, PAGE_H - 40, stroke=1, fill=0)

    # ---- text
    def text(self, x, y, s, size=None, font="sans", color="ink", align="left"):
        c = self.c
        c.setFont(FONTS[font], size or TYPE["body"])
        c.setFillColor(PALETTE[color])
        s = str(s if s is not None else "")
        if align == "right":
            c.drawRightString(x, y, s)
        elif align == "center":
            c.drawCentredString(x, y, s)
        else:
            c.drawString(x, y, s)

    def wrap(self, x, y, s, width, size=None, font="sans", color="ink", leading=None) -> float:
        """Draw wrapped text; returns the y below the last line."""
        size = size or TYPE["body"]
        words, line, lines = str(s or "").split(), "", []
        for w in words:
            t = f"{line} {w}".strip()
            if pdfmetrics.stringWidth(t, FONTS[font], size) > width and line:
                lines.append(line)
                line = w
            else:
                line = t
        if line:
            lines.append(line)
        for ln in lines:
            self.text(x, y, ln, size, font, color)
            y -= leading or size * 1.35
        return y

    def label_value(self, x, y, label, value, width=160) -> float:
        self.text(x, y, label.upper(), TYPE["small"] - 0.6, "sans_b", "muted")
        return self.wrap(x, y - 10, value, width, TYPE["body"], "sans", "ink") - 3

    # ---- ornaments
    def rule(self, y, x0=MARGIN, x1=PAGE_W - MARGIN, weight=0.5, color="gold"):
        self.c.setStrokeColor(PALETTE[color])
        self.c.setLineWidth(weight)
        self.c.line(x0, y, x1, y)

    def band(self, x, y, w, h, color="navy"):
        self.c.setFillColor(PALETTE[color])
        self.c.rect(x, y, w, h, stroke=0, fill=1)

    def emblem(self, cx, cy, r=16):
        """Faceted diamond: outline + crown/pavilion facets, gold on navy."""
        c = self.c
        top, mid, bot = cy + r * 0.62, cy + r * 0.18, cy - r
        left, right = cx - r, cx + r
        c.setFillColor(PALETTE["navy"])
        p = c.beginPath()
        p.moveTo(left + r * 0.35, top)
        p.lineTo(right - r * 0.35, top)
        p.lineTo(right, mid)
        p.lineTo(cx, bot)
        p.lineTo(left, mid)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
        c.setStrokeColor(PALETTE["gold"])
        c.setLineWidth(0.7)
        c.drawPath(p, stroke=1, fill=0)
        c.setLineWidth(0.4)
        for a, b in (
            ((left, mid), (right, mid)),
            ((left + r * 0.35, top), (cx - r * 0.3, mid)),
            ((cx - r * 0.3, mid), (cx, top)),
            ((cx, top), (cx + r * 0.3, mid)),
            ((cx + r * 0.3, mid), (right - r * 0.35, top)),
            ((cx - r * 0.3, mid), (cx, bot)),
            ((cx + r * 0.3, mid), (cx, bot)),
            ((left, mid), (cx, bot)),
            ((right, mid), (cx, bot)),
        ):
            c.line(a[0], a[1], b[0], b[1])

    def qr(self, x, y, data: str, size=58):
        q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
        q.add_data(data)
        q.make(fit=True)
        m = q.get_matrix()
        cell = size / len(m)
        self.c.setFillColor(PALETTE["navy"])
        for r, row in enumerate(m):
            for k, on in enumerate(row):
                if on:
                    self.c.rect(x + k * cell, y + size - (r + 1) * cell, cell, cell, stroke=0, fill=1)

    def table(self, x, y, cols, rows, foot=None, row_h=14) -> float:
        """cols: [(title, width, align)]; rows: lists of strings. Navy header, hairline rows, gold foot."""
        w = sum(c[1] for c in cols)
        self.band(x, y - row_h + 3, w, row_h, "navy")
        cx = x
        for t, cw, al in cols:
            self.text(cx + (cw - 4 if al == "right" else 4), y - row_h + 7, t, TYPE["small"], "sans_b", "white", al)
            cx += cw
        y -= row_h
        for r in rows:
            y -= row_h
            cx = x
            for (_t, cw, al), v in zip(cols, r, strict=False):
                self.text(cx + (cw - 4 if al == "right" else 4), y + 4, v, TYPE["body"], "sans", "ink", al)
                cx += cw
            self.rule(y, x, x + w, 0.2, "gold_soft")
        if foot:
            y -= row_h
            self.band(x, y, w, row_h, "gold_soft")
            cx = x
            for (_t, cw, al), v in zip(cols, foot, strict=False):
                self.text(cx + (cw - 4 if al == "right" else 4), y + 4, v, TYPE["body"], "sans_b", "navy", al)
                cx += cw
        return y - 6

    def stamp(self, text: str):
        c = self.c
        c.saveState()
        c.translate(PAGE_W / 2, PAGE_H / 2)
        c.rotate(28)
        c.setFillColor(PALETTE["red"])
        c.setFillAlpha(0.14)
        c.setFont(FONTS["serif_b"], 54)
        c.drawCentredString(0, 0, "CANCELLED")
        c.restoreState()
        self.text(PAGE_W / 2, PAGE_H - 30, text, TYPE["body"], "sans_b", "red", "center")

    def done(self) -> bytes:
        self.c.showPage()
        self.c.save()
        return self.buf.getvalue()


def rupees(paise: int | None) -> str:
    """₹ in Indian grouping, whole rupees when exact."""
    v = (paise or 0) / 100
    neg, v = v < 0, abs(v)
    whole, frac = int(v), round((v - int(v)) * 100)
    s = str(whole)
    head, tail = s[:-3], s[-3:]
    while len(head) > 2:
        tail = head[-2:] + "," + tail
        head = head[:-2]
    s = (head + "," + tail) if head else tail
    return f"{'-' if neg else ''}₹{s}" + (f".{frac:02d}" if frac else "")
