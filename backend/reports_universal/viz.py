"""R1-V: vector infographics for the book (REQ-492 / §2.5): faceted diamond, hero figure with one sparkle, KPI cards,
waterfall, donut with centre total, stacking grid, progress ring, ageing bar, horizontal bars. Every chart labels its
values directly. Vector only — no raster."""

from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, PolyLine, Rect, String, Wedge
from reportlab.lib.colors import Color, HexColor
from reportlab.platypus import Flowable

from reports_universal import royal as R
from services.elite.style import FONTS, PALETTE

SANS, SANS_B, SERIF_B = FONTS["sans"], FONTS["sans_b"], FONTS["serif_b"]
NAVY, GOLD, IVORY, INK = PALETTE["navy"], PALETTE["gold"], PALETTE["ivory"], PALETTE["ink"]
EMERALD, SOFT, MUTED, RED = PALETTE["emerald"], PALETTE["gold_soft"], PALETTE["muted"], PALETTE["red"]
CHAMPAGNE = HexColor("#D9C08A")
SKY = HexColor("#5B7DB1")
STATUS = {"Available": EMERALD, "Booked": NAVY, "Family": GOLD, "Hold": HexColor("#C77D2E"),
          "Landowner / blocked": MUTED, "Cancelled": RED}  # fmt: skip
SERIES = [NAVY, EMERALD, GOLD, SKY, MUTED, CHAMPAGNE]
W = 523  # portrait frame width


def short(paise) -> str:
    """Chart labels: the view's money scale when one is chosen (JRN-282), else compact ₹ Cr / ₹ L / ₹."""
    from reports_universal import engine as E

    if E.SCALE.get() in E.SCALES:
        return E.money(paise or 0)
    r = (paise or 0) / 100
    if abs(r) >= 1e7:
        return f"₹{r / 1e7:,.2f} Cr"
    if abs(r) >= 1e5:
        return f"₹{r / 1e5:,.2f} L"
    return f"₹{r:,.0f}"


def diamond(cx, cy, r, fill=GOLD, edge=NAVY) -> list:
    """Faceted diamond: crown + pavilion with three facet lines."""
    top, right, bot, left = (cx, cy + r), (cx + r * 0.8, cy + r * 0.25), (cx, cy - r), (cx - r * 0.8, cy + r * 0.25)
    g = [Polygon([*top, *right, *bot, *left], fillColor=fill, strokeColor=None)]
    mid = (cx, cy + r * 0.25)
    for a, b in ((right, left), (top, mid), (mid, bot)):
        g.append(Line(*a, *b, strokeColor=edge, strokeWidth=0.5))
    return g


def sparkle(cx, cy, r, fill=GOLD) -> Polygon:
    k = r * 0.22
    return Polygon([cx, cy + r, cx + k, cy + k, cx + r, cy, cx + k, cy - k, cx, cy - r, cx - k, cy - k, cx - r, cy,
                    cx - k, cy + k], fillColor=fill, strokeColor=None)  # fmt: skip


def hero(label: str, value: str, sub: str = "", w=W, h=64, size=28) -> Drawing:
    d = Drawing(w, h)
    d.add(String(0, h - 12, label.upper(), fontName=SANS_B, fontSize=7.5, fillColor=GOLD))
    d.add(String(0, h - 14 - size * 1.07, value, fontName=SERIF_B, fontSize=size, fillColor=NAVY))
    from reportlab.pdfbase.pdfmetrics import stringWidth

    d.add(sparkle(stringWidth(value, SERIF_B, size) + 9, h - 13 - size * 0.3, size * 0.21))
    if sub:
        d.add(String(0, h - 60, sub, fontName=SANS, fontSize=8, fillColor=INK))
    return d


def spark(vals, w=56, h=16) -> list:
    if len(vals) < 2:
        return []
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    pts = []
    for i, v in enumerate(vals):
        pts += [i * w / (len(vals) - 1), (v - lo) / span * h]
    return [PolyLine(pts, strokeColor=EMERALD, strokeWidth=0.9), Circle(pts[-2], pts[-1], 1.4, fillColor=EMERALD,
                                                                          strokeColor=None)]  # fmt: skip


TONE = {"total_due": RED, "overdue_amount": RED, "received": EMERALD, "cash_received": EMERALD,
        "account_received": EMERALD, "total_deal_value": HexColor("#8A6A22"), "total_agreement_value": HexColor("#8A6A22"),
        "total_p5": HexColor("#8A6A22"), "bills_raised": HexColor("#8A6A22")}  # fmt: skip
TEAL = HexColor("#0D5E58")
# 3R-E: each KPI's measure colour (sapphire / teal / emerald / amethyst / ruby; others navy)
MEASURE_OF = {"total_agreement_value": "agreement", "agreement_value": "agreement", "total_deal_value": "order",
              "bills_raised": "order", "order_raised": "order", "total_p5": "p5", "cash_received": "p5",
              "received": "p5", "account_received": "account", "total_due": "due", "overdue_amount": "due"}  # fmt: skip


class KpiCard(Flowable):
    """3R-E: a carved-in cube in its measure colour — still light streak, three-colour border, white numerals, the
    change chip vs the comparison and a tiny trend sparkline."""

    def __init__(self, label, value, chip=None, up=None, trend=None, w=126, h=66, tone=None, measure="navy"):
        super().__init__()
        self.measure = measure
        self.tone = tone or TEAL
        self.label, self.value, self.chip, self.up, self.trend, self.width, self.height = (
            label,
            value,
            chip,
            up,
            trend,
            w,
            h,
        )

    def draw(self):
        c, w, h = self.canv, self.width, self.height
        R.cube(c, 0, 0, w, h, R.dark(R.MEASURE[self.measure], 0.12), self.label[:25], self.value, "", (SANS, SANS_B), 5)
        if self.chip:
            c.saveState()
            c.setFillColor(Color(1, 1, 1, 0.18))
            c.roundRect(10, 8, min(len(self.chip) * 3.5 + 8, w - 72), 11, 5.5, stroke=0, fill=1)
            c.setFillColor(HexColor("#FFFFFF"))
            c.setFont(SANS_B, 6)
            c.drawString(14, 11, self.chip)
            c.restoreState()
        if self.trend:
            d = Drawing(w, h)
            for s in spark(self.trend):
                s = _shift(s, w - 66, 9)
                if isinstance(s, PolyLine):
                    s.strokeColor = HexColor("#FFFFFF")
                else:
                    s.fillColor = HexColor("#FFFFFF")
                d.add(s)
            d.drawOn(c, 0, 0)


ROYAL5 = [
    HexColor(x) for x in ("#2F6FE4", "#1FB5C9", "#2FA865", "#8A63D2", "#E0475B")
]  # sapphire teal emerald amethyst ruby


class Rule5(Flowable):
    """3R: the five-colour hairline under each section title, with one champagne-gold glint. Zero height."""

    def __init__(self, w=W, gem=15):
        super().__init__()
        self.width, self.height, self.gem = w, 0, gem

    def draw(self):
        c, seg = self.canv, self.width / len(ROYAL5)
        if self.gem:  # 3R-E REQ-636: the faceted diamond before the section title (the title is indented for it)
            R.diamond(self.canv, 7, self.gem, 6.5)
        c.saveState()
        c.setLineWidth(1.1)
        for i, col in enumerate(ROYAL5):
            c.setStrokeColor(col)
            c.line(i * seg, -2, (i + 1) * seg, -2)
        c.setFillColor(CHAMPAGNE)
        c.circle(seg * 2.5, -2, 1.3, stroke=0, fill=1)
        c.restoreState()


def _shift(s, dx, dy):
    if isinstance(s, PolyLine):
        p = s.points
        return PolyLine([v + (dx if i % 2 == 0 else dy) for i, v in enumerate(p)], strokeColor=s.strokeColor,
                        strokeWidth=s.strokeWidth)  # fmt: skip
    return Circle(s.cx + dx, s.cy + dy, s.r, fillColor=s.fillColor, strokeColor=None)


def ring(pct: float, label: str, sub: str, w=170, h=120) -> Drawing:
    d = Drawing(w, h)
    cx, cy, r = 56, h / 2, 44
    d.add(Circle(cx, cy, r, fillColor=None, strokeColor=SOFT, strokeWidth=9))
    p = max(0.0, min(pct, 100.0)) / 100
    if p > 0:
        d.add(Wedge(cx, cy, r + 4.5, 90 - 360 * p, 90, radius1=r - 4.5, fillColor=EMERALD, strokeColor=None))
    d.add(String(cx, cy - 4, f"{pct:.1f} %", fontName=SERIF_B, fontSize=14, fillColor=NAVY, textAnchor="middle"))
    d.add(String(cx, cy - 16, "collected", fontName=SANS, fontSize=6.5, fillColor=MUTED, textAnchor="middle"))
    d.add(String(112, cy + 8, label, fontName=SANS_B, fontSize=7.5, fillColor=NAVY))
    for i, line in enumerate(sub.split("\n")):
        d.add(String(112, cy - 6 - i * 11, line, fontName=SANS, fontSize=7, fillColor=INK))
    return d


def waterfall(steps: list[tuple[str, int]], total_label: str, w=W, h=230) -> Drawing:
    """Sources stack left to right; the last bar is the total. Each bar carries its own value label."""
    d = Drawing(w, h)
    total = sum(max(v, 0) for _, v in steps) or 1
    n = len(steps) + 1
    x0, base, top = 8, 44, h - 26
    bw, gap = (w - 16) / n * 0.62, (w - 16) / n
    acc = 0
    d.add(Line(x0, base, w - 8, base, strokeColor=GOLD, strokeWidth=0.5))
    for i, (name, v) in enumerate([*steps, (total_label, total)]):
        last = i == len(steps)
        lo = 0 if last else acc
        y0, y1 = base + lo / total * (top - base), base + (lo + max(v, 0)) / total * (top - base)
        x = x0 + i * gap + (gap - bw) / 2
        d.add(Rect(x, y0, bw, max(y1 - y0, 0.8), fillColor=NAVY if last else SERIES[(i + 1) % len(SERIES)],
                   strokeColor=None))  # fmt: skip
        if not last and i < len(steps) - 1:
            ny = base + (acc + max(v, 0)) / total * (top - base)
            d.add(Line(x + bw, ny, x + gap, ny, strokeColor=MUTED, strokeWidth=0.4, strokeDashArray=[2, 2]))
        d.add(String(x + bw / 2, y1 + 5, short(v), fontName=SANS_B, fontSize=7.4, fillColor=NAVY, textAnchor="middle"))
        d.add(String(x + bw / 2, y1 + 15, f"{v * 100 / total:.0f} %" if not last else "", fontName=SANS, fontSize=6.4,
                     fillColor=MUTED, textAnchor="middle"))  # fmt: skip
        for j, part in enumerate(_wrap(name, 16)):
            d.add(String(x + bw / 2, base - 12 - j * 9, part, fontName=SANS, fontSize=6.8, fillColor=INK,
                         textAnchor="middle"))  # fmt: skip
        if not last:
            acc += max(v, 0)
    return d


def _wrap(s, n):
    out, cur = [], ""
    for wd in s.split():
        if cur and len(cur) + len(wd) + 1 > n:
            out.append(cur)
            cur = wd
        else:
            cur = f"{cur} {wd}".strip()
    return [*out, cur][:3]


def donut(items: list[tuple[str, int]], centre: str, centre_sub: str, colors=None, w=W, h=170, money=False) -> Drawing:
    """Thick donut, total in the centre, legend with swatch + count + % in ink (readable whatever the slice colour)."""
    d = Drawing(w, h)
    r = min(72, h / 2 - 6)
    cx, cy = r + 8, h / 2
    tot = sum(v for _, v in items) or 1
    a = 90.0
    for i, (name, v) in enumerate(items):
        col = (colors or {}).get(name) or SERIES[i % len(SERIES)]
        sweep = 360 * v / tot
        if sweep > 0:
            d.add(Wedge(cx, cy, r, a - sweep, a, radius1=r * 0.56, fillColor=col, strokeColor=IVORY, strokeWidth=1.2))
        a -= sweep
    from reportlab.pdfbase.pdfmetrics import stringWidth

    fs = min(15.0, 15.0 * (r * 0.56 * 1.7) / max(stringWidth(centre, SERIF_B, 15), 1))  # fits inside the hole
    d.add(String(cx, cy + 1, centre, fontName=SERIF_B, fontSize=fs, fillColor=NAVY, textAnchor="middle"))
    d.add(String(cx, cy - 12, centre_sub, fontName=SANS, fontSize=6.8, fillColor=MUTED, textAnchor="middle"))
    narrow = w - (cx + r + 18) < 220
    step = 21 if narrow else 17
    lx, ly = cx + r + 18, h / 2 + len(items) * step / 2 - 6
    vx, px = (w - 50, w - 4) if not narrow else (lx + 16, None)
    for i, (name, v) in enumerate(items):
        col = (colors or {}).get(name) or SERIES[i % len(SERIES)]
        y = ly - i * step
        if narrow:
            d.add(Rect(lx, y - 1, 10, 10, fillColor=col, strokeColor=None))
            d.add(String(lx + 16, y + 3, name, fontName=SANS_B, fontSize=7.4, fillColor=INK))
            d.add(String(lx + 16, y - 6, f"{short(v) if money else f'{v:,}'} · {v * 100 / tot:.1f} %", fontName=SANS,
                         fontSize=6.6, fillColor=MUTED))  # fmt: skip
            continue
        d.add(Rect(lx, y - 1, 10, 10, fillColor=col, strokeColor=None))
        d.add(String(lx + 16, y + 1, name, fontName=SANS_B, fontSize=8, fillColor=INK))
        d.add(String(vx, y + 1, short(v) if money else f"{v:,}", fontName=SANS_B, fontSize=8, fillColor=NAVY,
                     textAnchor="end"))  # fmt: skip
        d.add(String(px, y + 1, f"{v * 100 / tot:.1f} %", fontName=SANS, fontSize=8, fillColor=MUTED,
                     textAnchor="end"))  # fmt: skip
    return d


def mini_donut(a: int, b: int, la: str, lb: str, title: str, w=250, h=96) -> Drawing:
    d = Drawing(w, h)
    cx, cy, r = 44, h / 2 - 4, 38
    tot = (a + b) or 1
    sweep = 360 * a / tot
    if a + b == 0:
        d.add(Circle(cx, cy, r - 8, fillColor=None, strokeColor=SOFT, strokeWidth=16))
    else:
        if a:
            d.add(Wedge(cx, cy, r, 90 - sweep, 90, radius1=r * 0.55, fillColor=NAVY, strokeColor=IVORY))
        if b:
            d.add(Wedge(cx, cy, r, 90 - 360, 90 - sweep, radius1=r * 0.55, fillColor=GOLD, strokeColor=IVORY))
    d.add(String(cx, cy - 3, f"{a * 100 / tot:.0f}:{b * 100 / tot:.0f}", fontName=SANS_B, fontSize=7.5, fillColor=NAVY,
                 textAnchor="middle"))  # fmt: skip
    d.add(String(96, h - 12, title.upper(), fontName=SANS_B, fontSize=6.6, fillColor=GOLD))
    for i, (name, v, col) in enumerate(((la, a, NAVY), (lb, b, GOLD))):
        y = h - 34 - i * 18
        d.add(Rect(96, y - 1, 8, 8, fillColor=col, strokeColor=None))
        d.add(String(108, y, name, fontName=SANS, fontSize=7.4, fillColor=INK))
        d.add(String(w - 4, y, short(v), fontName=SANS_B, fontSize=7.4, fillColor=NAVY, textAnchor="end"))
    return d


def band_bar(bands: list[tuple[str, int]], title: str, w=260, h=70) -> Drawing:
    """Ageing: one stacked bar of the four bands, each segment labelled with its value."""
    d = Drawing(w, h)
    cols = [EMERALD, GOLD, HexColor("#C77D2E"), RED]
    tot = sum(v for _, v in bands)
    d.add(String(0, h - 10, title.upper(), fontName=SANS_B, fontSize=6.6, fillColor=GOLD))
    y, bh = h - 36, 14
    if not tot:
        d.add(Rect(0, y, w, bh, fillColor=SOFT, strokeColor=None))
        d.add(
            String(w / 2, y + 4, "Nothing overdue", fontName=SANS_B, fontSize=7, fillColor=EMERALD, textAnchor="middle")
        )
    x = 0
    for i, (name, v) in enumerate(bands):
        seg = w * v / tot if tot else 0
        if seg:
            d.add(Rect(x, y, seg, bh, fillColor=cols[i], strokeColor=IVORY, strokeWidth=0.6))
        cx = i * w / 4 + w / 8
        d.add(Rect(i * w / 4 + 4, y - 14, 6, 6, fillColor=cols[i], strokeColor=None))
        d.add(String(i * w / 4 + 13, y - 13, name, fontName=SANS, fontSize=6.2, fillColor=INK))
        d.add(String(cx, y - 25, short(v) if v else "—", fontName=SANS_B, fontSize=6.8, fillColor=NAVY,
                     textAnchor="middle"))  # fmt: skip
        x += seg
    return d


def hbars(items: list[tuple[str, int]], w=W, row=13, title="") -> Drawing:
    """Top-N with a bar per row and the value written at its end."""
    h = len(items) * row + (18 if title else 6)
    d = Drawing(w, h)
    if title:
        d.add(String(0, h - 10, title.upper(), fontName=SANS_B, fontSize=6.6, fillColor=GOLD))
    hi = max((v for _, v in items), default=1) or 1
    lw = 170 if w > 450 else 130
    bw = w - lw - 62
    for i, (name, v) in enumerate(items):
        y = h - (18 if title else 6) - (i + 1) * row + 3
        d.add(String(0, y + 1, name[:34], fontName=SANS, fontSize=6.8, fillColor=INK))
        d.add(Rect(lw, y, max(bw * v / hi, 1), row - 5, fillColor=NAVY if i else GOLD, strokeColor=None))
        d.add(String(lw + bw * v / hi + 4, y + 1, short(v), fontName=SANS_B, fontSize=6.8, fillColor=NAVY))
    return d


def stack_grid(tower: str, flats: list[dict], w=W) -> Drawing:
    """Stacking plan: one row per floor (top floor on top), one cell per flat, coloured by status (family = gold)."""
    floors: dict = {}
    for f in flats:
        floors.setdefault(f.get("floor") if f.get("floor") is not None else 0, []).append(f)
    order = sorted(floors, key=lambda x: (str(type(x)), x), reverse=True)
    cols = max((len(v) for v in floors.values()), default=1)
    cw = min(34, (w - 40) / cols)
    ch = 11 if len(order) > 30 else 14
    h = len(order) * ch + 30
    d = Drawing(w, h)
    d.add(String(0, h - 11, tower, fontName=SERIF_B, fontSize=10, fillColor=NAVY))
    cnt: dict = {}
    for r, fl in enumerate(order):
        y = h - 22 - (r + 1) * ch
        d.add(String(30, y + ch / 2 - 3, str(fl), fontName=SANS, fontSize=5.6, fillColor=MUTED, textAnchor="end"))
        for c, f in enumerate(sorted(floors[fl], key=lambda z: z["flat"])):
            cnt[f["status"]] = cnt.get(f["status"], 0) + 1
            d.add(Rect(36 + c * cw, y, cw - 1.5, ch - 1.5, fillColor=STATUS.get(f["status"], SKY), strokeColor=None))
    x = w - 4
    for s, n in sorted(cnt.items(), key=lambda kv: -kv[1])[::-1]:
        txt = f"{s} {n}"
        from reportlab.pdfbase.pdfmetrics import stringWidth

        tw = stringWidth(txt, SANS, 6.6)
        x -= tw + 16
        d.add(Rect(x, h - 11, 7, 7, fillColor=STATUS.get(s, SKY), strokeColor=None))
        d.add(String(x + 10, h - 10, txt, fontName=SANS, fontSize=6.6, fillColor=INK))
    return d


def heat_color(v: int, hi: int) -> Color:
    """Ivory → champagne → amber: darker is larger; ink text stays readable on the darkest cell."""
    if not v or not hi:
        return HexColor("#FFFDF7")
    t = 0.15 + 0.85 * v / hi
    a, b = (0.99, 0.97, 0.92), (0.85, 0.60, 0.33)
    return Color(*(x + (y - x) * t for x, y in zip(a, b, strict=True)))


def stage_bars(stages: list[dict], w=W, h=118) -> Drawing:
    """Per stage: billed (navy) beside received (emerald), billed value written on top."""
    d = Drawing(w, h)
    d.add(String(0, h - 10, "BILLED AND RECEIVED BY STAGE", fontName=SANS_B, fontSize=6.6, fillColor=GOLD))
    for i, (n, col) in enumerate((("Billed", NAVY), ("Received", EMERALD))):
        d.add(Rect(w - 130 + i * 66, h - 10, 7, 7, fillColor=col, strokeColor=None))
        d.add(String(w - 120 + i * 66, h - 9, n, fontName=SANS, fontSize=6.6, fillColor=INK))
    if not stages:
        return d
    hi = max(s["billed"] for s in stages) or 1
    base, top = 22, h - 30
    gap = w / len(stages)
    bw = min(16, gap * 0.32)
    d.add(Line(0, base, w, base, strokeColor=GOLD, strokeWidth=0.5))
    for i, s in enumerate(stages):
        x = i * gap + gap / 2
        for j, (v, col) in enumerate(((s["billed"], NAVY), (s["received"], EMERALD))):
            d.add(Rect(x - bw + j * bw, base, bw - 1, max((top - base) * v / hi, 0.6), fillColor=col, strokeColor=None))
        d.add(String(x, base + (top - base) * s["billed"] / hi + 3, short(s["billed"]), fontName=SANS_B, fontSize=5.6,
                     fillColor=NAVY, textAnchor="middle"))  # fmt: skip
        d.add(String(x, base - 9, s["stage"][:12], fontName=SANS, fontSize=5.6, fillColor=INK, textAnchor="middle"))
    return d
