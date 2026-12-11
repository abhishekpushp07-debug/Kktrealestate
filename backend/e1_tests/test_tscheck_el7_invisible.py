import json
from _el import OWNER, ensure_codes, staff_client, admin_client


def _actions(c, path):
    r = c.get(path, params={"limit": 50})
    if r.status_code != 200:
        return r.status_code, []
    j = r.json()
    items = j.get("items", j) if isinstance(j, dict) else j
    return 200, [json.dumps(i) for i in items if isinstance(i, dict)]


def is_el(x):
    return '"el.' in x or "locked company" in x or "Emergency Lock" in x or "Company locked" in x or "Company unlocked" in x or "unlocked company" in x


def test_el_invisible_to_non_owner():
    ensure_codes()
    a = admin_client()
    spec = a.get("/openapi.json").text.lower()
    assert "emergency" not in spec and "lock-pulse" not in spec and "/panic" not in spec
    for p in ("/history", "/audit-logs", "/admin/audit-logs"):
        st, rows = _actions(a, p)
        assert p == "/admin/audit-logs" or (st == 200 and rows), (p, st)
        assert not [x for x in rows if is_el(x)], (p, [x[:300] for x in rows if is_el(x)][:2])
    for p in ("/admin/ops", "/health"):
        r = a.get(p)
        if r.status_code == 200:
            assert "emergency" not in r.text.lower(), p
    o = staff_client(OWNER)
    found = []
    for p in ("/history", "/audit-logs", "/admin/audit-logs"):
        st, rows = _actions(o, p)
        found += [x for x in rows if is_el(x)]
    assert any(("el.locked" in x or "Company locked" in x or "locked company" in x) for x in found) and any(("el.unlocked" in x or "Company unlocked" in x or "unlocked company" in x) for x in found), found[:3]
