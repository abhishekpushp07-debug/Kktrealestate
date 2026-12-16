"""3T Q-117 / REQ-715: the on-screen lump sum (frontend lib/money.js mulRound) equals the server's
price_model.line_amount to the rupee over 50 rate × area pairs, decimals included."""

import json
import random
import subprocess
from pathlib import Path

from services.price_model import cost_totals, line_amount

JS = Path(__file__).resolve().parents[2] / "frontend" / "src" / "lib" / "money.js"


def _pairs():
    r = random.Random(3115)
    out = [(4567.89, 1234.56), (4500, 1250), (0.5, 1), (1.005, 1000), (200, 1234.56), (3333.33, 3)]
    while len(out) < 50:
        out.append((round(r.uniform(1, 25000), r.choice([0, 1, 2])), round(r.uniform(100, 9000), r.choice([0, 1, 2]))))
    return out


def test_lump_sum_parity_50_pairs():
    pairs = _pairs()
    src = JS.read_text().replace("export const ", "const ")
    js = f"{src}\nconsole.log(JSON.stringify({json.dumps(pairs)}.map(([r,a]) => mulRound(r, a))));"
    got = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    want = [line_amount({"mode": "per_sqft", "rate": r}, a) for r, a in pairs]
    bad = [(p, g, w) for p, g, w in zip(pairs, got, want, strict=True) if g != w]
    assert bad == [], bad
    assert want[0] == 5639334  # JRN-385: 1,234.56 sq ft × ₹4,567.89
    assert want[1] == 5625000  # JRN-375: ₹56,25,000


RULES = ["none", "nearest_100", "nearest_1000"]


def test_lump_sum_parity_with_project_rounding():
    """3T fix (iteration 37): the screen's flat line = cost_totals' flat for every project rounding rule."""
    pairs = _pairs() + [(4500, 1.11), (1, 50), (1, 150), (1, 500), (1, 1500), (3, 16.5)]
    src = JS.read_text().replace("export const ", "const ")
    cases = [(r, a, rule) for r, a in pairs for rule in RULES]
    js = f"{src}\nconsole.log(JSON.stringify({json.dumps(cases)}.map(([r,a,u]) => roundRule(mulRound(r, a), u))));"
    got = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    want = [cost_totals({"flat": {"mode": "per_sqft", "rate": r}}, a, u)["flat"] for r, a, u in cases]
    bad = [(c, g, w) for c, g, w in zip(cases, got, want, strict=True) if g != w]
    assert bad == [], bad
    by = {(r, a, u): w for (r, a, u), w in zip(cases, want, strict=True)}
    assert by[(4567.89, 1234.56, "none")] == 5639334
    assert by[(4567.89, 1234.56, "nearest_100")] == 5639300  # the tester's Shree Ganesh Heights case
    assert by[(4567.89, 1234.56, "nearest_1000")] == 5639000
    assert by[(1, 50, "nearest_100")] == 100 and by[(1, 500, "nearest_1000")] == 1000  # ties go up, as server
