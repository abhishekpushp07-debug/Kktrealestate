"""phase-oa2-r1 (REQ-1180…1188): single-flight per key, the per-process cold-build cap with a bounded wait and a fixed
line (429 SLOW_DOWN + Retry-After), and reuse of the website's fresh answer. In process, with the engine faked."""

import asyncio
import time

import pytest

from core.errors import ApiError
from routers import owner_app as OA
from services import ttlcache

WU = {"id": "u1", "company_id": "c1", "permissions": [], "project_scope": ["*"], "role_ids": []}


@pytest.fixture()
def engine(monkeypatch):
    calls, live = [], {"now": 0, "peak": 0, "secs": 0.2}

    async def run(code, user, f, section=None):
        calls.append((code, f.model_dump().get("as_of")))
        live["now"] += 1
        live["peak"] = max(live["peak"], live["now"])
        await asyncio.sleep(live["secs"])
        live["now"] -= 1
        return {"code": code, "as_of": f.model_dump().get("as_of")}

    async def stamp():
        return "lab-stamp"

    monkeypatch.setattr(OA.PW, "_run", run)
    monkeypatch.setattr(
        OA.PW, "_key", lambda code, user, fd, today, tail="": f"pw:{code}:{user['company_id']}:{fd}:{today}"
    )
    monkeypatch.setattr(OA.PW, "_public", lambda out: out)
    monkeypatch.setattr(OA.OR, "shape", lambda code, out: dict(out, t=1))
    monkeypatch.setattr(ttlcache, "data_stamp", stamp)
    monkeypatch.setitem(OA.COLD, "max", 2)
    monkeypatch.setitem(OA.COLD, "line", 20)
    monkeypatch.setitem(OA.COLD, "wait_s", 5.0)
    ttlcache.clear_all()
    yield calls, live
    ttlcache.clear_all()


def _fd(day):
    return {"as_of": day}


def test_two_phones_same_key_build_once_and_get_the_same_answer(engine):
    calls, _ = engine
    a, b = asyncio.run(_both(lambda: OA.prepared("FIN-3", WU, _fd("2026-01-01"))))
    assert len(calls) == 1 and a == b  # JRN-672 / REQ-1180, REQ-1181


async def _both(fn):
    return await asyncio.gather(fn(), fn())


def test_cold_builds_never_exceed_the_cap(engine):
    calls, live = engine

    async def go():
        return await asyncio.gather(*(OA.prepared("FIN-3", WU, _fd(f"2026-01-{d:02d}")) for d in range(1, 7)))

    out = asyncio.run(go())
    assert len(out) == 6 and len(calls) == 6 and live["peak"] == 2  # REQ-1182


def test_a_cold_request_waits_at_most_the_bound_then_slow_down(engine, monkeypatch):
    monkeypatch.setitem(OA.COLD, "wait_s", 0.3)
    engine[1]["secs"] = 1.0

    async def go():
        return await asyncio.gather(*(OA.prepared("FIN-1", WU, _fd(f"2026-02-{d:02d}")) for d in range(1, 4)),
                                    return_exceptions=True)  # fmt: skip

    t = time.perf_counter()
    out = asyncio.run(go())
    bad = [x for x in out if isinstance(x, Exception)]
    assert len(bad) == 1 and isinstance(bad[0], ApiError)  # REQ-1183
    assert bad[0].status_code == 429 and bad[0].code == "SLOW_DOWN" and bad[0].extra["retry_after"] >= 1
    assert time.perf_counter() - t < 2.0


def test_a_full_line_answers_slow_down_at_once(engine, monkeypatch):
    monkeypatch.setitem(OA.COLD, "line", 0)
    engine[1]["secs"] = 0.5
    seen = {}

    async def late():
        await asyncio.sleep(0.05)
        t = time.perf_counter()
        try:
            await OA.prepared("PRJ-1", WU, _fd("2026-03-09"))
        except ApiError as e:
            seen["e"], seen["ms"] = e, (time.perf_counter() - t) * 1000

    async def go():
        await asyncio.gather(
            OA.prepared("PRJ-1", WU, _fd("2026-03-01")), OA.prepared("PRJ-1", WU, _fd("2026-03-02")), late()
        )

    asyncio.run(go())
    assert seen["e"].status_code == 429 and seen["e"].code == "SLOW_DOWN" and seen["ms"] < 100  # REQ-1184


def test_the_websites_fresh_answer_is_reused_without_a_slot(engine, monkeypatch):
    monkeypatch.setitem(OA.COLD, "max", 1)
    monkeypatch.setitem(OA.COLD, "wait_s", 0.1)
    engine[1]["secs"] = 0.5
    day = "2026-04-01"
    k = f"{OA.PW._key('FIN-3', WU, OA.PW.Filters(**_fd(day)).model_dump(), OA.clock.today().isoformat())}|lab-stamp"
    ttlcache.put(k, {"code": "FIN-3", "as_of": day}, 60)
    before = OA.BUILDS["reused"]

    async def go():  # the only slot is busy with another key; the reused answer must not wait for it
        first = asyncio.create_task(OA.prepared("FIN-1", WU, _fd("2026-04-02")))
        await asyncio.sleep(0.05)
        second = await OA.prepared("FIN-3", WU, _fd(day))
        await first
        return second, await OA.website_fresh("FIN-3", WU, _fd(day))

    got, fresh = asyncio.run(go())
    assert fresh is True and got["as_of"] == day and OA.BUILDS["reused"] == before + 1  # REQ-1187


def test_the_limits_are_optional_settings():
    assert OA.COLD["max"] >= 1 and OA.COLD["line"] >= 0 and OA.COLD["wait_s"] == 5.0


def test_owner_app_calls_take_turns_and_a_full_line_slows_down(monkeypatch):
    monkeypatch.setitem(OA.TURN, "max", 1)
    monkeypatch.setitem(OA.TURN, "line", 1)
    live, out = {"now": 0, "peak": 0}, []

    async def call(i):
        try:
            async for _ in OA.turn():  # the dependency as FastAPI runs it
                live["now"] += 1
                live["peak"] = max(live["peak"], live["now"])
                await asyncio.sleep(0.1)
                live["now"] -= 1
            out.append(200)
        except ApiError as e:
            out.append((e.status_code, e.code, e.extra["retry_after"]))

    async def go():
        await asyncio.gather(*(call(i) for i in range(3)))

    asyncio.run(go())
    assert live["peak"] == 1 and out.count(200) == 2 and (429, "SLOW_DOWN", 5) in out  # REQ-1186 / REQ-1184


class _Coll:
    def __init__(self, rows):
        self.rows = rows

    async def find_one(self, q, proj=None):
        return next((r for r in self.rows if all(r.get(k) == v or (isinstance(v, dict) and r.get(k) is not None)
                                                for k, v in q.items())), None)  # fmt: skip

    async def update_one(self, q, u):
        return None


@pytest.fixture()
def keyed(monkeypatch):
    """One device key, checked once and held by this process; the 'other worker' writes only to the shared DB."""
    st = {"stamp": "s1", "checks": 0, "revoked": False, "perm": True}
    users, cos = [{"id": "u1", "company_id": "h", "is_active": True}], [{"id": "h", "status": "Active"}]
    grants: list = []
    fake = type("DB", (), {"users": _Coll(users), "companies": _Coll(cos), "user_direct_permissions": _Coll(grants),
                           "owner_app_links": _Coll([])})()  # fmt: skip

    async def check(request, home, key):
        st["checks"] += 1
        if st["revoked"] or not users[0]["is_active"] or cos[0]["status"] == "Suspended" or not st["perm"]:
            raise ApiError(*OA.REVOKED)
        return {"id": "l1", "last_seen_at": OA.now_iso()}, dict(users[0]), cos[0], {"role_names": ["Owner"]}

    async def home():
        return "h"

    async def stamp():
        return st["stamp"]

    monkeypatch.setattr(OA, "db", fake)
    monkeypatch.setattr(OA, "_check", check)
    monkeypatch.setattr(OA, "_home", home)
    monkeypatch.setattr(OA, "_bearer", lambda r: "key-1")
    monkeypatch.setattr(ttlcache, "data_stamp", stamp)

    async def fresh(home, uid):  # LANE1: the lane reads the stamp and the person/company check in one round trip
        return await stamp(), await OA._still_on(home, uid)

    monkeypatch.setattr(OA, "_fresh", fresh)
    monkeypatch.setattr(OA.S, "is_owner", lambda u: True)
    OA._AUTH.clear()
    yield st, users, cos, grants
    OA._AUTH.clear()


def _call():
    async def go():
        try:
            await OA.device(None, None)
            return 200
        except ApiError as e:
            return (e.status_code, e.code)

    return asyncio.run(go())


def test_a_checked_key_is_reused_while_nothing_changed(keyed):
    st = keyed[0]
    assert _call() == _call() == 200 and st["checks"] == 1


@pytest.mark.parametrize("cause", ["revoke", "permission_loss", "deactivate_audited", "deactivate_ops", "suspend_ops"])
def test_every_cause_is_refused_on_the_very_next_call(keyed, cause):
    st, users, cos, _ = keyed
    assert _call() == 200 and _call() == 200 and st["checks"] == 1  # this process holds the checked key
    # the write lands on the other worker: audited writes move the shared stamp; ops edits move nothing
    if cause == "revoke":
        st["revoked"], st["stamp"] = True, "s2"
    elif cause == "permission_loss":
        st["perm"], st["stamp"] = False, "s2"
    elif cause == "deactivate_audited":
        users[0]["is_active"], st["stamp"] = False, "s2"
    elif cause == "deactivate_ops":
        users[0]["is_active"] = False
    else:
        cos[0]["status"] = "Suspended"
    assert _call() == (401, "LINK_REVOKED") and st["checks"] == 2  # OA1 Q-237: the very next call


def test_a_person_with_a_time_limited_grant_is_checked_on_every_call(keyed):
    st, _, _, grants = keyed
    grants.append({"user_id": "u1", "expires_at": "2099-01-01T00:00:00+00:00"})
    assert _call() == _call() == 200 and st["checks"] == 2


def test_the_cause_writes_move_the_shared_stamp():
    from services import stamps

    for a in (
        "ownerapp.revoked",
        "ownerapp.unlinked",
        "user.update",
        "role.update",
        "role.deactivate",
        "company.suspend",
    ):
        assert not ttlcache._NOISE.match(a) and stamps.domains_of(a) == ("other",), a  # bumped beside the audit row
