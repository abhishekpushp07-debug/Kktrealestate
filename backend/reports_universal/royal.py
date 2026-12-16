"""3R-D royal print language (REQ-634…643): luminous page washes, frosted cards on pre-blurred soft shadows, faceted
cut-in KPI cubes and hexagons, faceted diamond markers, glossy-banded tables. Vector everywhere except the shadows,
which are Pillow rasters made on first use and cached in memory (no file reads at import — REQ-643)."""

import io
import math
from functools import lru_cache

from reportlab.lib import colors
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import FILL_EVEN_ODD

MEASURE = {  # the owner's measure colours
    "agreement": HexColor("#1F4FB8"),  # sapphire
    "order": HexColor("#0E8796"),  # teal
    "p5": HexColor("#0F9D63"),  # emerald
    "account": HexColor("#7A3FC0"),  # amethyst
    "due": HexColor("#C2185B"),  # ruby
    "gold": HexColor("#B8954A"),
    "navy": HexColor("#14213D"),
}
WHITE = colors.white
# 3R-E REQ-646/648: each box's three complementary border colours (the screen uses the same trios)
_H = HexColor
TRIO = {
    "due": (_H("#E0475B"), _H("#E8A598"), _H("#F3E1B5")),  # ruby, rose-gold, champagne
    "agreement": (_H("#2F6FE4"), _H("#A8D8F0"), _H("#C9D1DC")),  # sapphire, ice-blue, silver
    "p5": (_H("#2FA865"), _H("#A6E8C6"), _H("#E3C25A")),  # emerald, mint, gold
    "order": (_H("#1FB5C9"), _H("#7FE3EC"), _H("#EFE7D6")),  # teal, aqua, pearl
    "account": (_H("#8A63D2"), _H("#CDB6F0"), _H("#E8A598")),  # amethyst, lilac, rose-gold
}
TRIO["navy"] = TRIO["gold"] = TRIO["order"]  # neutral boxes: the brand teal trio


def trio_for(base):
    for k, v in MEASURE.items():
        if v.hexval() == base.hexval():
            return TRIO[k]
    return TRIO["order"]


def mix(c: Color, other: Color, t: float) -> Color:
    return Color(
        c.red + (other.red - c.red) * t, c.green + (other.green - c.green) * t, c.blue + (other.blue - c.blue) * t
    )


def light(c, t=0.35):
    return mix(c, WHITE, t)


def dark(c, t=0.35):
    return mix(c, colors.black, t)


@lru_cache(maxsize=64)
def _shadow_png(w: int, h: int, r: int, blur: int, alpha: int, scale: int = 2) -> bytes:
    from PIL import Image, ImageDraw, ImageFilter

    pad = blur * 2
    im = Image.new("LA", ((w + 2 * pad) * scale, (h + 2 * pad) * scale), (0, 0))
    ImageDraw.Draw(im).rounded_rectangle(
        [pad * scale, pad * scale, (pad + w) * scale, (pad + h) * scale], radius=r * scale, fill=(20, alpha)
    )
    im = im.filter(ImageFilter.GaussianBlur(blur * scale / 2))
    out = io.BytesIO()
    im.convert("RGBA").save(out, "PNG", optimize=True)
    return out.getvalue()


def soft_shadow(c, x, y, w, h, r=14, blur=14, alpha=70, dy=-6):
    """A diffused shadow under a floating card (pre-blurred raster, cached by size)."""
    pad = blur * 2
    png = _shadow_png(int(w), int(h), int(r), int(blur), int(alpha))
    c.drawImage(ImageReader(io.BytesIO(png)), x - pad, y - pad + dy, w + 2 * pad, h + 2 * pad, mask="auto")


def _rr(c, x, y, w, h, r):
    p = c.beginPath()
    p.roundRect(x, y, w, h, r)
    return p


def grad_rr(c, x, y, w, h, r, top, bottom, x0=None, y0=None, x1=None, y1=None):
    c.saveState()
    c.clipPath(_rr(c, x, y, w, h, r), stroke=0, fill=0)
    c.linearGradient(x if x0 is None else x0, y + h if y0 is None else y0, x if x1 is None else x1,
                     y if y1 is None else y1, (top, bottom), extend=True)  # fmt: skip
    c.restoreState()


def page_wash(c, w, h):
    """Luminous page: aqua → lilac → peach with two soft glows."""
    c.saveState()
    c.linearGradient(0, h, w, 0, (HexColor("#E3F4FA"), HexColor("#F1ECFB"), HexColor("#FFF3E6")), (0, 0.55, 1),
                     extend=True)  # fmt: skip
    c.radialGradient(w * 0.12, h * 0.9, w * 0.55, (Color(1, 1, 1, 0.85), Color(1, 1, 1, 0)), extend=False)
    c.radialGradient(w * 0.95, h * 0.12, w * 0.5, (Color(0.75, 0.9, 1, 0.55), Color(1, 1, 1, 0)), extend=False)
    c.restoreState()


def _ring(c, outer, inner, x, y, w, h, trio):
    """REQ-648: a three-colour gradient border — the even-odd ring between two paths, filled corner to corner."""
    c.saveState()
    p = c.beginPath()
    outer(p)
    inner(p)
    c.clipPath(p, stroke=0, fill=0, fillMode=FILL_EVEN_ODD)
    c.linearGradient(x, y + h, x + w, y, trio, (0, 0.5, 1), extend=True)
    c.restoreState()


def _poly_into(pts):
    def f(p):
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        p.close()

    return f


def _rr_into(x, y, w, h, r):
    return lambda p: p.roundRect(x, y, w, h, r)


def streak(c, clip, x, y, w, h, alpha=0.3, at=0.42):
    """REQ-648: the still light ray — a soft "/" band across the box from corner to opposite corner (vector)."""
    c.saveState()
    p = c.beginPath()
    clip(p)
    c.clipPath(p, stroke=0, fill=0)
    d = math.hypot(w, h)
    ux, uy = w / d, -h / d  # along the top-left → bottom-right diagonal
    px, py = -uy, ux  # across it
    mx, my = x + w * at, y + h * (1 - at)
    for half, a in ((d * 0.09, alpha * 0.25), (d * 0.05, alpha * 0.45), (d * 0.022, alpha)):
        pts = [(mx + ux * s1 + px * s2 * d, my + uy * s1 + py * s2 * d) for s1, s2 in
               ((-half, -1), (half, -1), (half, 1), (-half, 1))]  # fmt: skip
        c.setFillColor(WHITE)
        c.setFillAlpha(a)
        c.drawPath(_poly(c, pts), stroke=0, fill=1)
    c.restoreState()


def carve(c, x, y, w, h, r, depth=0.14):
    """REQ-644 carved in: a dark top-left inner edge, a light bottom-right inner edge, a thin white lip."""
    c.saveState()
    c.clipPath(_rr(c, x, y, w, h, r), stroke=0, fill=0)
    c.setLineWidth(3.2)
    c.setStrokeColor(Color(0.05, 0.12, 0.25, depth))
    c.drawPath(_rr(c, x + 1.3, y - 1.3, w, h, r), stroke=1, fill=0)
    c.setLineWidth(2.2)
    c.setStrokeColor(Color(1, 1, 1, 0.9))
    c.drawPath(_rr(c, x - 1.1, y + 1.1, w, h, r), stroke=1, fill=0)
    c.restoreState()
    c.saveState()
    c.setStrokeColor(Color(1, 1, 1, 0.95))
    c.setLineWidth(1.3)
    c.drawPath(_rr(c, x - 0.9, y - 0.9, w + 1.8, h + 1.8, r + 0.9), stroke=1, fill=0)
    c.restoreState()


def royal_box(c, x, y, w, h, r, trio=None, ray=0.22, depth=0.14):
    """Every non-KPI box: carved in, a still corner-to-corner ray and a three-colour border (REQ-644/648)."""
    carve(c, x, y, w, h, r, depth)
    if ray:
        streak(c, _rr_into(x, y, w, h, r), x, y, w, h, ray)
    _ring(c, _rr_into(x, y, w, h, r), _rr_into(x + 1.5, y + 1.5, w - 3, h - 3, max(r - 1.5, 0)), x, y, w, h,
          trio or TRIO["order"])  # fmt: skip


def frost_card(c, x, y, w, h, r=16, tint=None, inset=True):
    """A large rounded frosted card — carved into the page (3R-E) or floating on a soft shadow (raised)."""
    if not inset:
        soft_shadow(c, x, y, w, h, r)
    c.saveState()
    c.setFillColor(Color(1, 1, 1, 0.78))
    c.drawPath(_rr(c, x, y, w, h, r), stroke=0, fill=1)
    c.clipPath(_rr(c, x, y, w, h, r), stroke=0, fill=0)
    t = tint or HexColor("#FFFFFF")
    c.linearGradient(x, y + h, x, y, (Color(1, 1, 1, 0.92), Color(t.red, t.green, t.blue, 0.35)), extend=False)
    c.restoreState()
    if inset:
        royal_box(c, x, y, w, h, r, ray=0.16, depth=0.1)
        return
    c.saveState()
    c.setStrokeColor(Color(1, 1, 1, 0.95))
    c.setLineWidth(1.2)
    c.drawPath(_rr(c, x + 0.6, y + 0.6, w - 1.2, h - 1.2, r - 0.6), stroke=1, fill=0)
    c.restoreState()


def _facets(c, outer, inner, base, lit_dir=(-1, 1)):
    """Bevel ring between two polygons: edges facing the light (top-left) lighter, the rest darker."""
    n = len(outer)
    for i in range(n):
        a, b = outer[i], outer[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        nx, ny = ey, -ex  # outward normal for counter-clockwise points
        ln = math.hypot(nx, ny) or 1
        dot = (nx * lit_dir[0] + ny * lit_dir[1]) / (ln * math.hypot(*lit_dir))
        col = light(base, 0.18 + 0.42 * dot) if dot > 0 else dark(base, 0.12 - 0.38 * dot)
        p = c.beginPath()
        p.moveTo(*a)
        p.lineTo(*b)
        p.lineTo(*inner[(i + 1) % n])
        p.lineTo(*inner[i])
        p.close()
        c.setFillColor(col)
        c.drawPath(p, stroke=0, fill=1)


def _poly(c, pts):
    p = c.beginPath()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


def _face(c, pts, base, inset=False):
    c.saveState()
    c.clipPath(_poly(c, pts), stroke=0, fill=0)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    stops = (dark(base, 0.2), light(base, 0.08)) if inset else (light(base, 0.12), dark(base, 0.22))
    c.linearGradient(min(xs), max(ys), max(xs), min(ys), stops, extend=True)
    c.restoreState()


def _bevel(c, outer, inner, base, inset):
    """Raised: lit top-left edges + drop shadow. Inset (carved in): shading reversed + a light lip on the page."""
    if inset:
        c.saveState()
        c.setStrokeColor(Color(1, 1, 1, 0.95))
        c.setLineWidth(1.6)
        c.drawPath(_poly(c, outer), stroke=1, fill=0)
        c.restoreState()
    _facets(c, outer, inner, base, lit_dir=(1, -1) if inset else (-1, 1))
    _face(c, inner, base, inset)


def _fit(c, txt, font, size, width):
    while size > 4.8 and c.stringWidth(txt, font, size) > width:
        size -= 0.2
    return size


def hexagon(c, cx, cy, R, base, label, value, sub="", fonts=("Helvetica", "Helvetica-Bold"), vsize=None, inset=True):
    """A faceted cut-in hexagon in its measure colour, white numerals."""
    outer = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    k = 0.84
    inner = [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in outer]
    if not inset:
        soft_shadow(c, cx - R * 0.8, cy - R * 0.8, R * 1.6, R * 1.6, r=R * 0.6, blur=10, alpha=80, dy=-5)
    _bevel(c, outer, inner, base, inset)
    if inset:
        streak(c, _poly_into(outer), cx - R, cy - R, 2 * R, 2 * R, 0.3)
        ring_in = [(cx + (x - cx) * 0.955, cy + (y - cy) * 0.955) for x, y in outer]
        _ring(c, _poly_into(outer), _poly_into(ring_in), cx - R, cy - R, 2 * R, 2 * R, trio_for(base))
    c.setFillColor(WHITE)
    lines = label.upper().split("\n")
    room = R * 1.18  # inner padding: labels stay well inside the facets
    ls = min(_fit(c, t, fonts[0], max(5.6, R * 0.13), room) for t in lines)
    c.setFont(fonts[0], ls)
    for j, t in enumerate(lines):
        c.drawCentredString(cx, cy + R * 0.3 + (len(lines) - 1 - j) * (ls + 1.6), t)
    c.setFont(fonts[1], _fit(c, value, fonts[1], vsize or R * 0.3, room))
    c.drawCentredString(cx, cy - R * 0.08, value)
    if sub:
        c.setFont(fonts[0], max(5.4, R * 0.12))
        c.drawCentredString(cx, cy - R * 0.38, sub)


def cube(c, x, y, w, h, base, label, value, sub="", fonts=("Helvetica", "Helvetica-Bold"), bevel=6, inset=True):
    """A faceted cut-in cube tile: light top-left edges, dark bottom-right edges, white numerals."""
    if not inset:
        soft_shadow(c, x, y, w, h, r=6, blur=9, alpha=75, dy=-4)
    outer = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    inner = [
        (x + bevel, y + bevel),
        (x + w - bevel, y + bevel),
        (x + w - bevel, y + h - bevel),
        (x + bevel, y + h - bevel),
    ]
    _bevel(c, outer, inner, base, inset)
    if inset:
        streak(c, _poly_into(outer), x, y, w, h, 0.22)
        _ring(c, _poly_into(outer), _poly_into([(x + 1.8, y + 1.8), (x + w - 1.8, y + 1.8), (x + w - 1.8, y + h - 1.8),
              (x + 1.8, y + h - 1.8)]), x, y, w, h, trio_for(base))  # fmt: skip
    c.setFillColor(WHITE)
    c.setFont(fonts[0], 6.4)
    c.drawString(x + bevel + 6, y + h - bevel - 12, label.upper())
    c.setFont(fonts[1], _fit(c, value, fonts[1], 15, w - 2 * bevel - 12))
    c.drawString(x + bevel + 6, y + h / 2 - 9, value)
    if sub:
        c.setFont(fonts[0], 6.4)
        c.drawString(x + bevel + 6, y + bevel + 5, sub)


def recessed(c, x, y, w, h, r=9, tint=HexColor("#EAF2F8"), trio=None):
    """A tile pressed into the card (carved in, still ray, three-colour border)."""
    grad_rr(c, x, y, w, h, r, mix(tint, colors.black, 0.05), light(tint, 0.5))
    if trio is not False:
        royal_box(c, x, y, w, h, r, trio, ray=0.3, depth=0.16)
        return
    c.saveState()
    c.setLineWidth(1.1)
    c.setStrokeColor(Color(0, 0.1, 0.25, 0.16))
    p = c.beginPath()
    p.moveTo(x + r, y + h)
    p.lineTo(x + w - r, y + h)
    p.moveTo(x, y + r)
    p.lineTo(x, y + h - r)
    c.drawPath(p, stroke=1, fill=0)
    c.setStrokeColor(Color(1, 1, 1, 0.95))
    p = c.beginPath()
    p.moveTo(x + r, y)
    p.lineTo(x + w - r, y)
    p.moveTo(x + w, y + r)
    p.lineTo(x + w, y + h - r)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def diamond(c, cx, cy, r, base=HexColor("#2E7BE0")):
    """💎 faceted diamond section marker, vector."""
    top = cy + r * 0.45
    crown = [(cx - r, top), (cx - r * 0.55, cy + r * 0.95), (cx + r * 0.55, cy + r * 0.95), (cx + r, top)]
    c.setFillColor(light(base, 0.35))
    c.drawPath(_poly(c, crown), stroke=0, fill=1)
    c.setFillColor(light(base, 0.7))
    c.drawPath(_poly(c, [(cx - r * 0.55, cy + r * 0.95), (cx, top), (cx + r * 0.55, cy + r * 0.95)]), stroke=0, fill=1)
    c.setFillColor(base)
    c.drawPath(_poly(c, [(cx - r, top), (cx, cy - r), (cx, top)]), stroke=0, fill=1)
    c.setFillColor(dark(base, 0.3))
    c.drawPath(_poly(c, [(cx, top), (cx, cy - r), (cx + r, top)]), stroke=0, fill=1)


def table(c, x, y_top, widths, head, rows, base, fonts, money=(), row_h=17, total=None, r=10):
    """Rounded table: glossy header band in the section colour, soft zebra rows, optional total band."""
    w = sum(widths)
    n = len(rows) + 1 + (1 if total else 0)
    h = n * row_h
    y = y_top - h
    c.saveState()
    c.clipPath(_rr(c, x, y, w, h, r), stroke=0, fill=0)
    c.setFillColor(WHITE)
    c.rect(x, y, w, h, stroke=0, fill=1)
    hy = y_top - row_h
    c.linearGradient(x, y_top, x, hy, (light(base, 0.12), dark(base, 0.18)), extend=False)
    c.setFillColor(Color(1, 1, 1, 0.22))
    c.rect(x, hy + row_h / 2, w, row_h / 2, stroke=0, fill=1)
    for i in range(len(rows)):
        if i % 2:
            c.setFillColor(light(base, 0.93))
            c.rect(x, hy - (i + 1) * row_h, w, row_h, stroke=0, fill=1)
    if total:
        ty = y
        c.linearGradient(x, ty + row_h, x, ty, (light(base, 0.78), light(base, 0.66)), extend=False)
    c.restoreState()

    def put(vals, yy, font, size, col):
        cx = x
        for j, (v, cw) in enumerate(zip(vals, widths)):
            c.setFont(font, size)
            c.setFillColor(col)
            s = str(v)
            if j in money or isinstance(v, (int, float)):
                c.drawRightString(cx + cw - 7, yy, s)
            else:
                c.drawString(cx + 7, yy, s)
            cx += cw

    put(head, hy + 5.5, fonts[1], 7.4, WHITE)
    for i, rw in enumerate(rows):
        put(rw, hy - (i + 1) * row_h + 5.5, fonts[0], 7.6, MEASURE["navy"])
    if total:
        put(total, y + 5.5, fonts[1], 7.6, dark(base, 0.35))
    royal_box(c, x, y, w, h, r, trio_for(base), ray=0.1, depth=0.1)
    return y
