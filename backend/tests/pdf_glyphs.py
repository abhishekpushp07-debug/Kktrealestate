"""R0 fix: prove a character is really drawable in a PDF — mapped by ToUnicode AND backed by a real glyph in the embedded font."""

import io
import re

from fontTools.ttLib import TTFont
from pypdf import PdfReader


def _tounicode(stream: bytes) -> dict[int, str]:
    s = stream.decode("latin-1")
    out = {}
    for blk in re.findall(r"beginbfchar(.*?)endbfchar", s, re.S):
        for code, uni in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            out[int(code, 16)] = chr(int(uni, 16))
    for blk in re.findall(r"beginbfrange(.*?)endbfrange", s, re.S):
        for a, b, uni in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            for i, code in enumerate(range(int(a, 16), int(b, 16) + 1)):
                out[code] = chr(int(uni, 16) + i)
    return out


def drawable(pdf: bytes, ch: str = "₹") -> list[str]:
    """Names of embedded fonts in which `ch` is used and has a non-empty glyph. Raises if a font maps it to nothing."""
    ok = []
    for page in PdfReader(io.BytesIO(pdf)).pages:
        fonts = (page.get("/Resources") or {}).get("/Font") or {}
        for ref in fonts.values():
            f = ref.get_object()
            if "/ToUnicode" not in f:
                continue
            codes = [c for c, u in _tounicode(f["/ToUnicode"].get_object().get_data()).items() if u == ch]
            if not codes:
                continue
            desc = f.get("/FontDescriptor") or (f["/DescendantFonts"][0].get_object().get("/FontDescriptor"))
            ff = desc.get_object()["/FontFile2"].get_object().get_data()
            tt = TTFont(io.BytesIO(ff))
            cmap = {}
            for t in tt["cmap"].tables:
                cmap.update(t.cmap)
            order = tt.getGlyphOrder()
            for code in codes:
                g = cmap.get(code) or (order[code] if code < len(order) else None)
                assert g and g != ".notdef", f"{f['/BaseFont']}: code {code} for {ch!r} has no glyph"
                glyph = tt["glyf"][g]
                assert glyph.numberOfContours != 0, f"{f['/BaseFont']}: {ch!r} glyph {g} is empty"
            ok.append(str(f["/BaseFont"]))
    return ok
