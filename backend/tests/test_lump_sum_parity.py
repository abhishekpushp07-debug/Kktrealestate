"""3T Q-117 / REQ-715: the on-screen lump sum (frontend lib/money.js mulRound) equals the server's
price_model.line_amount to the rupee over 50 rate × area pairs, decimals included."""

import json
import random
import subprocess
from pathlib import Path

from services.price_model import line_amount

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
