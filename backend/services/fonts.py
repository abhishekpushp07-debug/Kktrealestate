"""Ship-safe PDF fonts: the TTFs in backend/assets/fonts, else the embedded subsets in services/elite/_fontdata.py.
Nothing here runs at import; registration is lazy (first PDF build) and never raises for a missing file."""

import base64
import io
import logging
import os

log = logging.getLogger("fonts")
ALL = (
    "NotoSans-Regular.ttf",
    "NotoSans-Bold.ttf",
    "NotoSerif-Regular.ttf",
    "NotoSerif-Bold.ttf",
    "DejaVuSans.ttf",
    "DejaVuSans-Bold.ttf",
    "DejaVuSans-Oblique.ttf",
    "DejaVuSansMono.ttf",
)
# a file with no subset of its own falls back to its family's subset
_SUBSET_OF = {"DejaVuSans-Oblique.ttf": "DejaVuSans.ttf", "DejaVuSansMono.ttf": "DejaVuSans.ttf"}
_WARNED: set[str] = set()


def font_dir() -> str:
    return os.environ.get("KKT_FONT_DIR") or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts"
    )


def missing() -> list[str]:
    d = font_dir()
    return [f for f in ALL if not os.path.isfile(os.path.join(d, f))]


def status() -> dict:
    m = missing()
    return {
        "ok": not m,
        "missing": m,
        "mode": "files" if not m else "embedded subset",
        "label": "PDF fonts: files present" if not m else f"PDF fonts missing: {', '.join(m)}",
    }


def source(file: str):
    """A path when the TTF ships, else the embedded subset bytes (logged once per file)."""
    p = os.path.join(font_dir(), file)
    if os.path.isfile(p):
        return p
    if file not in _WARNED:
        _WARNED.add(file)
        log.warning("PDF font %s missing in %s — using the embedded subset", file, font_dir())
    from services.elite._fontdata import FONTS

    return io.BytesIO(base64.b64decode("".join(FONTS[_SUBSET_OF.get(file, file)])))


def register(name: str, file: str, force: bool = False):
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    if force or name not in pdfmetrics.getRegisteredFontNames():
        if force:  # reportlab keeps an earlier font of the same name (e.g. the Type1 Helvetica a canvas touched)
            pdfmetrics._fonts.pop(name, None)
        pdfmetrics.registerFont(TTFont(name, source(file)))
