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
bad = []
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
for p in pick:
    if p <= len(doc):
        doc[p - 1].get_pixmap(dpi=70).save(f"{out_dir}/page_{p:04d}.png")
print(
    json.dumps(
        {"file": src, "pages": len(doc), "toc": len(doc.get_toc()), "problems": bad[:20], "problem_count": len(bad)}
    )
)
