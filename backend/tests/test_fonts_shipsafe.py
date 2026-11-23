"""Ship-safe fonts: PDFs draw ₹ (and ✓) with the TTF files present AND with them removed (embedded subsets)."""

import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = r"""
import sys; sys.path.insert(0, ".")
from services.elite.style import Page
from services import fonts
from tests.pdf_glyphs import drawable
p = Page("probe")
p.text(40, 700, "Total ₹1,23,456 · paid", 12, "sans_b")
p.text(40, 680, "Serif ₹9,876", 12, "serif")
p.c.setFont("EliteSym", 10); p.c.drawString(40, 660, "✓ ◆")
pdf = p.done()
import services.pdf as P
P._load()
from reportlab.pdfgen.canvas import Canvas
import io
b = io.BytesIO(); c = Canvas(b, invariant=1); c.setFont("Helvetica", 10); c.drawString(40, 700, "GST ₹500 ✓"); c.showPage(); c.save()
ok_e, ok_h = drawable(pdf), drawable(b.getvalue())
assert len(ok_e) >= 2 and ok_h, (ok_e, ok_h)
assert drawable(pdf, "✓"), "EliteSym ✓"
print(fonts.status()["mode"], len(pdf))
"""


@pytest.mark.parametrize("mode", ["files", "embedded subset"])
def test_rupee_drawable_with_and_without_font_files(mode, tmp_path):
    env = {**os.environ, **({"KKT_FONT_DIR": str(tmp_path)} if mode != "files" else {})}
    r = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-1500:]
    assert r.stdout.split()[0:2] == mode.split()[:2] or r.stdout.startswith(mode), r.stdout


def test_no_font_is_registered_at_import():
    code = "import sys; sys.path.insert(0,'.'); import server; from reportlab.pdfbase import pdfmetrics as m; " \
           "print([n for n in m.getRegisteredFontNames() if n.startswith('Elite')])"  # fmt: skip
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env={**os.environ, "KKT_FONT_DIR": "/nonexistent"},
                       capture_output=True, text=True, timeout=120)  # fmt: skip
    assert r.returncode == 0, r.stderr[-1500:]
    assert r.stdout.strip().endswith("[]")


def test_shipped_py_copies_equal_their_source_files():
    import json

    import yaml

    sys.path.insert(0, ROOT)
    from route_perms_data import DATA
    from services.alerts_default import RULES

    assert DATA == json.loads(open(os.path.join(ROOT, "route_perms.json")).read())
    assert RULES == yaml.safe_load(open(os.path.join(ROOT, "ops", "alerts.yaml")).read())


def test_book_bar_chart_on_zero_data():
    sys.path.insert(0, ROOT)
    from reports_universal import book

    assert book._bars_l([], [[], [], []], ["P5 mode", "Account", "Home loan"]) is not None
