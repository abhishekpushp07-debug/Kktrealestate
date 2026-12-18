"""JRN-568/571 + JRN-570: each test company sees only its own records; A's searches/filters return nothing of B/KKT;
A acting on B's/KKT's real ids is refused (403/404) and B's/KKT's records are unchanged."""
import pytest
from _mc3 import cli, items, cid, kkt_cid, one, DB

LISTS = ["/projects", "/bookings", "/payments", "/customers", "/leads", "/roles", "/users", "/history"]


@pytest.mark.parametrize("who,code", [("A", "TS7101"), ("B", "TS7202"), ("AS", "TS7101")])
def test_own_lists_only_own_company(who, code):
    c, me = cli(who), cid(code)
    seen = 0
    for p in LISTS:
        r = c.get(p)
        if who == "AS" and r.status_code == 403:
            continue
        assert r.status_code == 200, (p, r.status_code, r.text[:200])
        rows = items(r)
        if p in ("/bookings", "/payments", "/customers", "/leads") and who != "AS":
            assert rows, f"{who} has no {p}"
        bad = [x.get("id") for x in rows if x.get("company_id") not in (None, me)]
        assert not bad, (p, bad[:3])
        seen += len(rows)
    assert seen > 0


def test_search_and_filters_return_nothing_foreign():
    a = cli("A")
    bc = one("customers", cid("TS7202"))
    kb = one("bookings", kkt_cid(), is_active=True) or one("bookings", kkt_cid())
    b_ids = {d["id"] for coll in ("customers", "bookings", "leads", "projects") for d in DB[coll].find({"company_id": cid("TS7202")}, {"id": 1})}
    probes = [bc["full_name"], bc["phone"][-10:], kb["booking_number"]]
    for q in probes:
        for p, k in [("/search", "q"), ("/customers", "search"), ("/bookings", "search"), ("/leads", "search"), ("/payments", "search")]:
            r = a.get(p, params={k: q})
            assert r.status_code in (200, 400, 422), (p, q, r.status_code)
            t = r.text.replace(f'"query":"{q}"', '')
            assert q not in t or r.status_code != 200 or q == kb["booking_number"] and one("bookings", cid("TS7101"), booking_number=q), (p, q, t[:300])
            assert not any(i in t for i in b_ids), (p, q)
    # filter option lists / palette-style lookups
    for p in ["/history/options", "/powerful/lead-options", "/customers/rm-options"]:
        r = a.get(p)
        if r.status_code == 200:
            assert bc["full_name"] not in r.text and not any(i in r.text for i in b_ids), p


def _targets(company_id):
    t = {}
    for coll in ("bookings", "customers", "payments", "documents", "leads", "roles", "users"):
        d = one(coll, company_id)
        if d:
            t[coll] = d["id"]
    return t


def _snap(company_id, tg):
    return {k: {x: v for x, v in (DB[k].find_one({"id": i}, {"_id": 0}) or {}).items() if x != "last_seen_at" and x != "last_login_at"}
            for k, i in tg.items()}


@pytest.mark.parametrize("target", ["TS7202", "KKT"])
def test_acting_on_foreign_ids_refused_and_unchanged(target):
    tc = kkt_cid() if target == "KKT" else cid("TS7202")
    tg = _targets(tc)
    assert {"bookings", "customers", "payments", "leads", "roles", "users"} <= set(tg), tg
    before = _snap(tc, tg)
    a = cli("A")
    calls = [
        ("get", f"/bookings/{tg['bookings']}", None), ("get", f"/bookings/{tg['bookings']}/ledger", None),
        ("get", f"/bookings/{tg['bookings']}/statement.pdf", None), ("post", f"/bookings/{tg['bookings']}/cancel", {"reason": "tscheck"}),
        ("post", f"/bookings/{tg['bookings']}/recompute", {}),
        ("get", f"/customers/{tg['customers']}", None), ("patch", f"/customers/{tg['customers']}", {"full_name": "tscheck hijack", "version": 1}),
        ("post", f"/customers/{tg['customers']}/deactivate", {"reason": "tscheck"}),
        ("get", f"/payments/{tg['payments']}", None), ("get", f"/payments/{tg['payments']}/receipt.pdf", None),
        ("post", f"/payments/{tg['payments']}/reverse", {"reason": "tscheck"}),
        ("get", f"/leads/{tg['leads']}", None), ("patch", f"/leads/{tg['leads']}", {"name": "tscheck hijack"}),
        ("post", f"/leads/{tg['leads']}/stage", {"status": "Lost", "lost_reason": "tscheck", "version": 1}),
        ("get", f"/roles/{tg['roles']}", None), ("patch", f"/roles/{tg['roles']}", {"name": "tscheck hijack"}),
        ("delete", f"/roles/{tg['roles']}", None),
        ("get", f"/users/{tg['users']}", None), ("patch", f"/users/{tg['users']}", {"name": "tscheck hijack"}),
        ("post", f"/users/{tg['users']}/reset-password", {"new_password": "Tscheck@98765"}),
        ("get", f"/history/record", {"entity_type": "booking", "entity_id": tg["bookings"]}),
    ]
    if "documents" in tg:
        calls += [("get", f"/documents/{tg['documents']}/download", None), ("delete", f"/documents/{tg['documents']}", None)]
    if target == "KKT":  # never risk destructive calls against real KKT data; B (tscheck) gets the full set
        calls = [x for x in calls if not (x[0] == "delete" or x[1].endswith(("/cancel", "/reverse", "/reset-password", "/deactivate")))]
    bad = []
    for m, p, body in calls:
        if m == "get":
            r = a.get(p, params=body) if body else a.get(p)
        elif m == "delete":
            r = a.delete(p)
        else:
            r = getattr(a, m)(p, json=body, headers={"Idempotency-Key": "tscheck-mc3-" + __import__("uuid").uuid4().hex})
        ok = r.status_code in (403, 404) or (p.startswith("/history/record") and r.status_code == 200 and not items(r))
        if not ok:
            bad.append((m, p, r.status_code, r.text[:120]))
    assert not bad, bad
    assert _snap(tc, tg) == before, "foreign records changed"
    # re-read as the owner: still readable/unchanged
    if target == "TS7202":
        b = cli("B")
        r = b.get(f"/bookings/{tg['bookings']}")
        assert r.status_code == 200 and r.json().get("id") == tg["bookings"]
        assert b.get(f"/customers/{tg['customers']}").json().get("full_name") != "tscheck hijack"
