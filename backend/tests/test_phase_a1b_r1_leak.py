"""Phase A1-b r1 · Q-131: an Account-only viewer gets zero P5 hint from any Powerful response (keys or values)."""

import json
import re

import requests

from services import clock
from tests.conftest import BASE
from tests.test_phase_a1a_powerful import _db, account_only_login

API = f"{BASE}/api"
LEAK = re.compile(r"p5|cash|counter", re.IGNORECASE)
DRILLS = {
    "FIN-1": [("all", None)],
    "FIN-2": [("all", None), ("flow", "collected"), ("flow", "prev"), ("kind", "In hand"), ("kind", "Bounced")],
    "FIN-3": [("all", None)],
}


def _data_names() -> set[str]:
    """Names that are customer / flat data (a test flat may be called "P5"); they are not labels."""
    db = _db()
    out = set()
    for b in db.bookings.find({}, {"_id": 0, "customer_name": 1, "flat_snapshot.flat_number": 1}):
        out |= {b.get("customer_name") or "", (b.get("flat_snapshot") or {}).get("flat_number") or ""}
    out |= {p.get("customer_name") or "" for p in db.payments.find({}, {"_id": 0, "customer_name": 1})}
    return {n for n in out if n and LEAK.search(n)}


def _walk(x, where: str, names: set[str], bad: list):
    if isinstance(x, dict):
        for k, v in x.items():
            if LEAK.search(k):
                bad.append(f"{where}: key {k}")
            _walk(v, f"{where}.{k}", names, bad)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            _walk(v, f"{where}[{i}]", names, bad)
    elif isinstance(x, str):
        s = x
        for n in names:
            s = s.replace(n, "")
        if LEAK.search(s):
            bad.append(f"{where}: {x[:80]}")


def test_account_only_responses_carry_no_p5_hint():
    names, bad = _data_names(), []
    fy = {"from_date": "2025-04-01", "to_date": clock.today().isoformat()}
    with account_only_login() as h:
        meta = requests.get(f"{API}/powerful/meta", headers=h, timeout=60).json()
        assert meta["account_only"] is True
        _walk(meta, "meta", names, bad)
        for code, fs in (("FIN-1", [{}, {"as_of": "2026-03-31"}]), ("FIN-2", [{}, fy]), ("FIN-3", [{}])):
            for f in fs:
                r = requests.post(f"{API}/powerful/fin/{code}", json={"filters": f}, headers=h, timeout=120)
                assert r.status_code == 200, r.text
                _walk(r.json(), f"{code}{json.dumps(f)}", names, bad)
                for by, id_ in DRILLS[code]:
                    body = {"filters": f, "by": by, "id": id_}
                    d = requests.post(f"{API}/powerful/fin/{code}/drill", json=body, headers=h, timeout=120).json()
                    _walk(d, f"{code} drill {by}={id_}", names, bad)
        forced = {"filters": fy | {"modes": ["CASH"]}}
        r = requests.post(f"{API}/powerful/fin/FIN-2", json=forced, headers=h, timeout=120).json()
        assert r["totals"]["receipts"] == 0 and not r["receipts"]  # asking for P5 mode by code returns nothing
    assert not bad, bad[:20]
