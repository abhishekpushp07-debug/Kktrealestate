"""LANE1 (REQ-1530…1534): the owner-app reader lane sends its fresh reads together; the answer, the refusals and the
shared rate-limit count are unchanged. Unit level (fakes for the database); the lab proves it on a copy."""

import asyncio
from types import SimpleNamespace

import pytest
from starlette.requests import Request

import db as dbmod
from core.errors import ApiError
from routers import owner_app as OA
from services import read_model_state, ttlcache

LINK, USER = {"id": "l1", "company_id": "co1", "last_seen_at": "2999-01-01T00:00:00+00:00"}, {"id": "u1"}


def _run(c):
    return asyncio.new_event_loop().run_until_complete(c)


def _req(key="k1"):
    return Request({"type": "http", "method": "GET", "path": "/api/owner-app/v1/sales/projects", "query_string": b"",
                    "headers": [(b"authorization", f"Bearer {key}".encode())], "client": ("127.0.0.1", 1)})  # fmt: skip


async def _none(*a, **k):
    return None


@pytest.fixture
def lane(monkeypatch):
    calls = {"check": 0, "count": [], "still": 0, "n": 0, "stamp": "s1", "on": True, "check_link": LINK}

    async def home():
        return "co1"

    async def stamp():
        return calls["stamp"]

    async def fresh(home, uid):  # the lane's one round trip: the data stamp + the person/company check
        calls["still"] += 1
        return calls["stamp"], calls["on"]

    async def check(request, home, key):
        calls["check"] += 1
        return calls["check_link"], USER, {"id": "co1"}, set()

    async def count(rl, lid):
        if not rl:
            return None
        calls["count"].append(lid)
        calls["n"] += 1
        return calls["n"], 17

    fake = SimpleNamespace(user_direct_permissions=SimpleNamespace(find_one=_none),
                           owner_app_links=SimpleNamespace(update_one=_none))  # fmt: skip
    for k, v in {"_home": home, "_fresh": fresh, "_check": check, "_count": count, "db": fake,
                 "role_of": lambda u, e: "Owner"}.items():  # fmt: skip
        monkeypatch.setattr(OA, k, v)
    monkeypatch.setattr(ttlcache, "data_stamp", stamp)
    monkeypatch.setattr(OA.S, "is_owner", lambda u: True)
    OA._AUTH.clear()
    yield calls
    OA._AUTH.clear()


def test_first_call_full_check_counts_once(lane):
    link, user = _run(OA.reader(_req(), None))
    assert link["id"] == "l1" and user["role_label"] == "Owner"
    assert lane["check"] == 1 and lane["count"] == ["l1"] and lane["still"] == 0


def test_checked_key_reads_together_and_skips_full_check(lane):
    _run(OA.reader(_req(), None))
    _run(OA.reader(_req(), None))
    assert lane["check"] == 1 and lane["still"] == 1 and lane["count"] == ["l1", "l1"]


def test_moved_stamp_rechecks_and_counts_once(lane):
    _run(OA.reader(_req(), None))
    lane["stamp"] = "s2"  # an audited write (revoke, unlink, role edit) anywhere
    _run(OA.reader(_req(), None))
    assert lane["check"] == 2 and lane["count"] == ["l1", "l1"]


def test_person_off_rechecks(lane):
    _run(OA.reader(_req(), None))
    lane["on"] = False
    lane["check_link"] = {**LINK, "id": "l2"}  # the full check answers for another link: that link is counted
    _run(OA.reader(_req(), None))
    assert lane["check"] == 2 and lane["count"] == ["l1", "l1", "l2"]


def test_refused_full_check_is_refused_first(lane, monkeypatch):
    async def revoked(request, home, key):
        raise ApiError(401, "Link revoked", "LINK_REVOKED")

    monkeypatch.setattr(OA, "_check", revoked)
    with pytest.raises(ApiError) as e:
        _run(OA.reader(_req(), None))
    assert e.value.code == "LINK_REVOKED" and lane["count"] == []


def test_over_the_limit_is_429_slow_down(lane):
    lane["n"] = 120
    with pytest.raises(ApiError) as e:
        _run(OA.reader(_req(), None))
    assert (e.value.status_code, e.value.code, e.value.extra) == (429, "SLOW_DOWN", {"retry_after": 17})


def test_device_routes_do_not_count(lane):
    _run(OA.device(_req(), None))
    assert lane["count"] == [] and lane["check"] == 1


def test_data_stamp_value_unchanged(monkeypatch):
    """Its three reads now go together; the value is built exactly as before (phase-bka3c's formula, here inline)."""
    import hashlib

    docs = [{"_id": "fin", "epoch": 3, "w": 9}, {"_id": "crm", "epoch": 1, "w": 2}]

    async def to_list(n):
        return list(docs)

    async def last(*a, **k):
        return {"_id": "65f0"}

    async def ver():
        return 7

    fake = SimpleNamespace(cache_stamps=SimpleNamespace(find=lambda q: SimpleNamespace(to_list=to_list)),
                           ledger_entries=SimpleNamespace(find_one=last))  # fmt: skip
    monkeypatch.setattr(dbmod, "db", fake)
    monkeypatch.setattr(read_model_state, "version", ver)
    st = sorted((str(d["_id"]), d["epoch"], tuple(sorted((k, v) for k, v in d.items() if k not in ("_id", "epoch")))) for d in docs)  # fmt: skip
    want = f"{hashlib.sha256(repr(st).encode()).hexdigest()[:12]}.65f0.7"
    assert _run(ttlcache._data_stamp_read()) == want


def test_count_is_the_shared_doc_acknowledged_by_the_primary(monkeypatch):
    seen = {}

    class RL:
        def with_options(self, **k):
            seen["wc"] = k["write_concern"].document
            return self

        async def find_one_and_update(self, q, u, **k):
            seen.update(q=q, u=u, k=k)
            return {"count": 4}

    monkeypatch.setattr(OA, "db", SimpleNamespace(rate_limits=RL()))
    n, retry = _run(OA._count(("ownerapp-reports", 60), "l9"))
    assert n == 4 and 1 <= retry <= 60 and seen["wc"] == {"w": 1}
    assert seen["q"]["bucket"] == "ownerapp-reports:l9" and seen["u"]["$inc"] == {"count": 1}
    assert seen["k"] == {"upsert": True, "return_document": True}
