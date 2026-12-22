"""MC1: home company, per-request company context (ASGI), per-company jobs, the per-collection observe/enforce switch
and the observation log. Platform rows live in platform_settings / scope_modes / scope_observations."""

import asyncio
import hashlib
import logging
import os
from datetime import UTC, datetime

from core import company_scope as cs
from db import db

log = logging.getLogger("kkt.scope")


async def load_home(persist: bool = True) -> str | None:
    """platform.home_company_id (the KKT company) — replaces every companies.find_one({})."""
    with cs.platform("home company"):
        doc = await db.platform_settings.find_one({"key": "home_company_id"}, {"_id": 0, "value": 1})
        cid = (doc or {}).get("value")
        if cid and not await db.companies.find_one({"id": cid}, {"_id": 1}):
            cid = None  # a re-seeded database: the stored home no longer exists
        if not cid:
            first = await db.companies.find({}, {"_id": 0, "id": 1}).sort([("created_at", 1), ("_id", 1)]).to_list(1)
            cid = first[0]["id"] if first else None
            if cid and persist:
                await db.platform_settings.update_one(
                    {"key": "home_company_id"},
                    {"$set": {"value": cid, "at": datetime.now(UTC).isoformat()}},
                    upsert=True,
                )
    cs.HOME["id"] = cid
    return cid


PROFILE_DEFAULTS = {
    "country": "India",
    "currency": "INR",
    "time_zone": "Asia/Kolkata",
    "wording_profile": "KKT classic",
}


async def company_profile_defaults() -> int:
    """REQ-1001: company profile fields with the KKT defaults (field-only, once; IST code paths are not changed)."""
    n = 0
    with cs.platform("company profile defaults"):
        async for c in db.companies.find({"profile": {"$exists": False}}, {"_id": 0, "id": 1, "address": 1}):
            state = (c.get("address") or {}).get("state")
            r = await db.companies.update_one(
                {"id": c["id"], "profile": {"$exists": False}},
                {"$set": {"profile": {**PROFILE_DEFAULTS, "state": state}}},
            )
            n += r.modified_count
    return n


async def home_company_id() -> str | None:
    return cs.HOME["id"] or await load_home()


async def home_company(projection: dict | None = None, sort=None) -> dict | None:
    """The home company's document (`sort` accepted for the old call shape; there is one home company)."""
    for _ in range(2):
        cid = await home_company_id()
        if not cid:
            return None
        with cs.platform("home company"):
            doc = await db.companies.find_one({"id": cid}, projection or {"_id": 0})
        if doc is not None:
            return doc
        cs.HOME["id"] = None  # re-seeded database: reload once
    return None


def host_company(host: str | None) -> str | None:
    """billpe.com (and every host today) resolves to the home company; per-company hosts are MC2+."""
    return cs.HOME["id"]


async def company_ids() -> list[str]:
    with cs.platform("list companies for a per-company job"):
        rows = await db.companies.find({}, {"_id": 0, "id": 1}).sort([("created_at", 1), ("_id", 1)]).to_list(None)
    return [r["id"] for r in rows]


def _merge(a, b):
    if a is None:
        return b
    if isinstance(a, dict) and isinstance(b, dict):
        out = dict(a)
        for k, v in b.items():
            out[k] = (
                out[k] + v
                if isinstance(v, (int, float)) and not isinstance(v, bool) and isinstance(out.get(k), (int, float))
                else out.get(k, v)
            )
        return out
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a + b
    return a


async def each_company(name: str, fn, *a, **kw):
    """REQ-998: a business job runs once per company, inside that company's context (results summed)."""
    out = None
    for cid in await company_ids():
        with cs.use_company(cid, f"job:{name}"):
            out = _merge(out, await fn(*a, **kw))
    return out


async def without_company(where: str, coro):
    """A background task that must set each company itself (the scheduler): starts with no company."""
    cs.COMPANY.set(None)
    cs.WHERE.set(where)
    return await coro


class CompanyContextMiddleware:
    """Pure ASGI (context set here reaches the endpoint): every request starts with its host's company; the ERP and
    portal sign-in dependencies then set the signed-in company."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        host = next((v.decode() for k, v in scope.get("headers") or () if k == b"host"), "")
        t1 = cs.COMPANY.set(host_company(host))
        t2 = cs.WHERE.set(f"{scope.get('method', '')} {scope.get('path', '')}")
        try:
            return await self.app(scope, receive, send)
        finally:
            cs.COMPANY.reset(t1)
            cs.WHERE.reset(t2)


async def refresh_modes() -> dict:
    gen = cs.LOCK_GEN[0]
    with cs.platform("scope switch"):
        rows = await db.scope_modes.find({}, {"_id": 0, "collection": 1, "mode": 1}).to_list(None)
        st = await db.platform_settings.find_one({"key": "mc1_stamping"}, {"_id": 0, "value": 1})
        sus = await db.companies.find({"status": "Suspended"}, {"_id": 0, "id": 1}).to_list(None)
        locked = await db.companies.find({"status": "Locked"}, {"_id": 0, "id": 1}).to_list(None)
    cs.apply_locked([c["id"] for c in locked], gen)  # EL1: lock_loop keeps it within 2 s
    cs.SUSPENDED.clear()
    cs.SUSPENDED.update(c["id"] for c in sus)  # MC2: every worker within 5 s; the console's own worker at once
    cs.MODES.clear()
    cs.MODES.update({r["collection"]: r["mode"] for r in rows if r.get("mode") == "enforce"})
    cs.STAMP["on"] = bool((st or {}).get("value"))
    return dict(cs.MODES)


async def refresh_locked() -> None:
    gen = cs.LOCK_GEN[0]
    with cs.platform("EL: locked set"):
        ids = await db.companies.distinct("id", {"status": "Locked"})
        resetting = await db.companies.distinct("id", {"launch_reset.state": "running"})
    cs.apply_locked(ids, gen)
    cs.RESETTING.clear()
    cs.RESETTING.update(
        resetting
    )  # LR1: an interrupted reset stays locked across restarts  # EL1-r2: a read begun before a lock/unlock here never writes the old state back


async def lock_loop() -> None:
    while True:  # EL1 Q-317: the LOCKED set alone every 2 s (one small read); the rest of the MC1 loop stays at 5 s
        await asyncio.sleep(2)
        try:
            await refresh_locked()
        except Exception:
            log.warning("locked-set refresh failed", exc_info=True)


async def verified(collection: str) -> bool:
    """MC1b: a collection is verified when its stamping check found 0 rows without a company."""
    with cs.platform("scope switch"):
        doc = await db.scope_modes.find_one({"collection": collection}, {"_id": 0, "verified": 1})
    return bool((doc or {}).get("verified"))


async def missing_now(collection: str) -> int:
    """Live count of rows the lock would hide (audit: only rows since the cutover; settings: company keys only)."""
    with cs.platform("scope switch"):
        q: dict = {"company_id": None}
        if collection in cs.AUDIT:
            st = await db.platform_settings.find_one({"key": "mc1_stamping"}, {"_id": 0, "cutover": 1})
            if not (st or {}).get("cutover"):
                return -1
            q["created_at"] = {"$gte": st["cutover"]}
        elif collection == "settings":
            q["key"] = {"$in": sorted(cs.COMPANY_SETTINGS)}
        return await db[collection].count_documents(q)


async def set_mode(collection: str, mode: str, by: str) -> dict:
    """REQ-1017: per-collection switch — instant rollback, no data change. A person's choice is pinned (auto never
    overrides an observe set by hand)."""
    with cs.platform("scope switch"):
        await db.scope_modes.update_one(
            {"collection": collection},
            {"$set": {"mode": mode, "at": datetime.now(UTC).isoformat(), "by": by, "pinned": by != "auto"}},
            upsert=True,
        )
    return await refresh_modes()


async def auto_enforce() -> list[str]:
    """MC1d (REQ-1013): each verified collection moves to enforce after a live re-check finds 0 rows it would hide."""
    if cs.LOCK_PHASE != "enforce" or os.environ.get("MC1_ENFORCE", "auto") == "off":
        return []
    on = []
    with cs.platform("scope switch"):
        rows = await db.scope_modes.find({"verified": True}, {"_id": 0}).to_list(None)
    for r in rows:
        if r.get("pinned") or r.get("mode") == "enforce":
            continue
        if await missing_now(r["collection"]) != 0:
            continue
        await set_mode(r["collection"], "enforce", "auto")
        on.append(r["collection"])
    await refresh_modes()
    return on


async def flush_observations() -> int:
    """Observations from this process → scope_observations (ops; counts only, no customer data)."""
    rows = list(cs.OBS.items())
    cs.OBS.clear()
    if not rows:
        return 0
    with cs.platform("scope observations"):
        for (coll, op, kind, site, where), (n, first, last) in rows:
            key = hashlib.sha1(f"{coll}|{op}|{kind}|{site}|{where}".encode()).hexdigest()
            await db.scope_observations.update_one(
                {"key": key},
                {"$inc": {"count": n}, "$max": {"last_at": last}, "$min": {"first_at": first},
                 "$setOnInsert": {"collection": coll, "op": op, "kind": kind, "site": site, "where": where}},
                upsert=True,
            )  # fmt: skip
    return len(rows)


async def loop() -> None:
    while True:
        try:
            await load_home(persist=False)  # a re-seeded database gets its new home company within seconds
            await refresh_modes()
            await flush_observations()
        except Exception:
            log.warning("scope switch refresh / observation flush failed", exc_info=True)
        await asyncio.sleep(5)


async def summary() -> dict:
    await flush_observations()
    with cs.platform("scope observations"):
        rows = await db.scope_observations.aggregate(
            [{"$group": {"_id": {"c": "$collection", "k": "$kind"}, "sites": {"$sum": 1}, "count": {"$sum": "$count"}}}]
        ).to_list(None)
    return {
        "modes": dict(cs.MODES),
        "stamping": cs.STAMP["on"],
        "home_company_id": cs.HOME["id"],
        "stats": dict(cs.STATS),
        "by_collection": sorted(
            (
                {"collection": r["_id"]["c"], "kind": r["_id"]["k"], "sites": r["sites"], "count": r["count"]}
                for r in rows
            ),
            key=lambda r: (-r["count"], r["collection"] or "", r["kind"] or ""),  # ORD5: then collection, kind
        ),
    }
