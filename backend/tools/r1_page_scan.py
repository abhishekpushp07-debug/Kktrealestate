"""R1 Q-82 page scan: every page has header + footer text and a page number, no "cash", no negative due, no empty page;
renders chosen pages to PNG for visual inspection. Usage: python tools/r1_page_scan.py book.pdf out_dir 1,2,3,40"""

import json
import os
import re
import sys

import fitz  # PyMuPDF (scratch venv /tmp/pm)

src, out_dir, pick = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
os.makedirs(out_dir, exist_ok=True)
doc = fitz.open(src)
bad, empty = [], []
for i, pg in enumerate(doc, 1):
    t = pg.get_text()
    h = pg.rect.height
    top = " ".join(b[4] for b in pg.get_text("blocks") if b[1] < 60)
    bottom = " ".join(b[4] for b in pg.get_text("blocks") if b[3] > h - 60)
    if len(t.strip()) < 40:
        bad.append((i, "empty"))
    if re.search(r"\bcash\b", t, re.IGNORECASE):
        bad.append((i, "cash"))
    if re.search(r"₹\s?-\s?\d|-₹\s?\d", t):
        bad.append((i, "negative amount"))
    if i > 1 and (not top.strip() or str(i) not in bottom):
        bad.append((i, "header/footer"))
    if i > 1 and "Ties to ledger" not in t:  # every non-cover page carries the stamp
        bad.append((i, "no ties stamp"))
    # V1: no Python objects, raw paise, null words or text past the right margin
    for pat, why in (
        (r"ParaFrag|frags|\{'", "python object"),
        (r"(?<![₹\d,.+])(?![6-9]\d{9}(?!\d))\d{10,}", "raw integer"),
        (r"\b(None|null|nan|NaN)\b", "null word"),
    ):
        if re.search(pat, t):
            bad.append((i, why))
    w = pg.rect.width
    if any(b[2] > w - 30 for b in pg.get_text("blocks") if b[4].strip()):
        bad.append((i, "overflow right margin"))
    # V5: content fills the page unless it is the cover, a divider (full-page navy) or the contents
    dr = pg.get_drawings()
    divider = any(d.get("rect") and d["rect"].width > w - 2 and d["rect"].height > h - 2 and d.get("fill") for d in dr)
    if i > 1 and not divider and not t.lstrip().startswith("Contents") and "Contents" not in t[:200]:
        ys = [b[3] for b in pg.get_text("blocks") if 60 < b[3] < h - 50] + [
            d["rect"].y1 for d in dr if d.get("rect") and 60 < d["rect"].y1 < h - 50
        ]
        used = (max(ys) - 58) / (h - 106) if ys else 0
        if used < 0.6 and i < len(doc):
            empty.append((i, round(1 - used, 2)))
for p in pick:
    if p <= len(doc):
        doc[p - 1].get_pixmap(dpi=70).save(f"{out_dir}/page_{p:04d}.png")
print(
    json.dumps(
        {
            "file": src,
            "pages": len(doc),
            "toc": len(doc.get_toc()),
            "problems": bad[:20],
            "problem_count": len(bad),
            "over_40pct_empty": empty[:40],
            "empty_count": len(empty),
        }
    )
)
