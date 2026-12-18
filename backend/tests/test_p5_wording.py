"""3J v2 REQ-441 / Q-68: no visible "cash" word on screens — the off-book share is "P5 mode" (labels only)."""

import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parents[2] / "frontend" / "src"
WORD = re.compile(r"\bcash\b", re.IGNORECASE)
TEXT = re.compile(r">([^<>{}]*)<")
PLAIN = re.compile(r"[A-Za-z][^=<>{};`\"']*[^({,]")
LIT = re.compile(r"\"([^\"\n]*)\"|`([^`\n]*)`")
# a stored value / key next to its label, e.g. ["P5 mode", "cash", …] or value: "share:Cash"
VALUE_CTX = re.compile(r"(===|!==|value:|payment_category:|category ===|dataKey=|mode ===|case |\|\||\?|:|, )\s*$")


# MC4: Standard-English-only surfaces (never rendered for KKT); the gate below proves each one is gated.
STD_ONLY = {
    "components/v2/CashBand.jsx": 'user?.wording !== "standard_english"',
    "components/booking/CashInAgreementDialog.jsx": None,
    "lib/wording.js": None,
}


def test_standard_only_surfaces_are_gated():
    assert STD_ONLY["components/v2/CashBand.jsx"] in (SRC / "components/v2/CashBand.jsx").read_text()
    wiz = (SRC / "pages/BookingWizard.jsx").read_text()
    assert 'const std = user?.wording === "standard_english"' in wiz and "if (std && bset?.cash_popup" in wiz
    wl = (SRC / "lib/wording.js").read_text()
    assert "standard_english" in wl


def test_no_visible_cash_word_in_the_ui():
    bad = []
    for f in SRC.rglob("*.js*"):
        if "components/ui/" in str(f) or str(f.relative_to(SRC)) in STD_ONLY:
            continue
        for n, line in enumerate(f.read_text().splitlines(), 1):
            s = line.strip()
            if s.startswith(("//", "*", "/*", "import ")):
                continue
            if PLAIN.fullmatch(s) and WORD.search(s):  # JSX text that runs over several lines
                bad.append(f"{f.relative_to(SRC)}:{n}: {s[:60]}")
                continue
            for m in TEXT.finditer(line):
                if WORD.search(m.group(1)):
                    bad.append(f"{f.relative_to(SRC)}:{n}: {m.group(1).strip()[:60]}")
            for m in LIT.finditer(line):
                v = m.group(1) if m.group(1) is not None else m.group(2)
                v = re.sub(r"\$\{[^}]*\}?", "", v)  # template expressions are code, not words
                if not WORD.search(v) or re.fullmatch(r"[A-Za-z_./:-]*", v) and ("-" in v or "_" in v or "/" in v):
                    continue
                if (
                    v in ("share:Cash",)
                    or v in ("Cash", "cash", "CASH")
                    and (
                        VALUE_CTX.search(line[: m.start()])
                        or "value=" in line[: m.start()][-8:]
                        or "[" in line[: m.start()][-3:]
                    )
                ):
                    continue  # a stored value, not a label
                bad.append(f"{f.relative_to(SRC)}:{n}: {v[:60]}")
    assert not bad, bad
