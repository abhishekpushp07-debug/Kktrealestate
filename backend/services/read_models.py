"""Derived read models (recomputable, never a source of truth):
project_summaries, block_summaries, customer_summaries, dashboard_snapshots.
Maintained by the event bus (debounced ≤2 s) + a 60 s sweep; `recompute_all()` rebuilds everything."""

import asyncio
import contextlib
import hashlib
import importlib
import logging
from datetime import UTC, datetime, timedelta

from core import company_scope as _cs
from core.jobs import timed_job
from core.money import money_snapshot
from core.types import now_iso
from db import db
from events import bus, reconcile_outbox
from services import clock
from services import read_model_state as _state
from services import ttlcache as _ttl

log = logging.getLogger("kkt.readmodels")
_dirty = _state.dirty
DEBOUNCE_S = 2.0


def mark_dirty(project_id=None, block_id=None, customer_id=None, all_=False):
    if project_id:
        _dirty["projects"].add(project_id)
    if block_id:
        _dirty["blocks"].add(block_id)
    if customer_id:
        _dirty["customers"].add(customer_id)
    if all_:
        _dirty["all"] = True
    _ensure_task()


def _ensure_task():
    if _dirty["task"] is None or _dirty["task"].done():
        try:
            _dirty["task"] = asyncio.get_running_loop().create_task(_flush_later())
        except RuntimeError:
            pass


async def _flush_later():
    clock.AS_OF.set(None)  # the task copied its creator's context: a seeder X-As-Of must not date a later shared flush
    await asyncio.sleep(DEBOUNCE_S)
    await flush_owners()
    while _state.has_marks():  # marked while this flush ran (no new task was scheduled): never left for the 60 s sweep
        if not await flush_owners():  # CM: nothing could be taken → never spin
            break


_FLUSH_LOCK = asyncio.Lock()  # 5S S4: the debounced flush and the 60 s sweep must not interleave in one process —
# an older trends compute writing after a newer one left the month's buckets short of the latest receipt.


async def _invalidate_read_caches():
    """F-42: Home / dashboard / bootstrap responses are cached off these read models — drop them once the models are
    rebuilt (the event-time invalidation runs before this debounced rebuild, so a read in between cached stale totals)."""
    from services import ttlcache

    for p in ("home:", "dash:", "boot:"):
        ttlcache.invalidate(p)
    if __import__("os").environ.get("REDIS_URL"):
        from services import cache

        for p in ("home:", "dash:", "boot:"):
            await cache.delete("ttl:" + p)


async def flush():
    """One company's turn when a company context is set (the sweep, via each_company), else every owner's marks."""
    async with _FLUSH_LOCK:
        co = None if _cs.PLATFORM.get() is not None else _cs.COMPANY.get()
        return await _flush(only=co)


async def flush_owners():
    """The debounced flush: every pending mark, each company's group inside that company's context (CM rule 3)."""
    async with _FLUSH_LOCK:
        return await _flush()


async def _flush(only: str | None = None) -> int:
    """CM: route every mark to its owner company. With `only` set, other companies' marks stay pending (in memory and
    in read_model_marks) and the debounced task takes them in their own context. Returns the marks taken."""
    started = datetime.now(UTC)
    all_ = _dirty["all"]
    ps, bs, cs = _dirty["projects"], _dirty["blocks"], _dirty["customers"]
    _dirty.update({"all": False, "projects": set(), "blocks": set(), "customers": set()})
    try:
        own, proj_of = await _owners(ps, bs, cs)
        todo = set(all_) if isinstance(all_, set) else set(await _company_ids()) if all_ else set()
    except Exception:
        log.exception("read model refresh failed")
        return 0
    groups: dict = {}
    for i, (kind, xs) in enumerate((("p", ps), ("b", bs), ("c", cs))):
        for x in xs:
            groups.setdefault(own.get((kind, x)), (set(), set(), set()))[i].add(x)
    order = [c for c in (*groups, *sorted(todo - set(groups))) if c is not None] + ([None] if None in groups else [])
    taken, back = 0, False
    for co in order:
        g = groups.get(co, (set(), set(), set()))
        if only and co not in (only, None):  # CM rule 1: another company's marks are left pending
            for k, xs in zip(("projects", "blocks", "customers"), g, strict=True):
                _dirty[k] |= xs
            back = True
            continue
        taken += len(g[0]) + len(g[1]) + len(g[2]) + (co in todo)
        with _cs.use_company(co) if co is not None else contextlib.nullcontext():
            await _flush_group(co, *g, proj_of, todo, started)
    if todo - ({only} if only else set(todo)):
        _dirty["all"] = todo - {only}
        back = True
    if back:
        _ensure_task()
    return taken


async def _company_ids() -> list:
    return await importlib.import_module("services.company_home").company_ids()


async def _owners(ps: set, bs: set, cs: set):
    """CM rule 4: each mark's owner comes from the scope itself (marks carry no owner, so old code's and another
    replica's marks route the same way). Reads only id / project_id / company_id of the marked ids."""
    with _cs.platform("read models: route each marked scope to its company"):
        blks = await db.blocks.find(
            {"id": {"$in": list(bs)}}, {"_id": 0, "id": 1, "project_id": 1, "company_id": 1}
        ).to_list(None)
        pall = ps | {b["project_id"] for b in blks}
        prjs = await db.projects.find({"id": {"$in": list(pall)}}, {"_id": 0, "id": 1, "company_id": 1}).to_list(None)
        cus = await db.customers.find({"id": {"$in": list(cs)}}, {"_id": 0, "id": 1, "company_id": 1}).to_list(None)
        own = {("b", x["id"]): x.get("company_id") for x in blks}
        own |= {("p", x["id"]): x.get("company_id") for x in prjs}
        own |= {("c", x["id"]): x.get("company_id") for x in cus}
        gone = [(k, x) for k, xs in (("b", bs), ("p", ps), ("c", cs)) for x in xs if (k, x) not in own]
        if gone:  # CM rule 2: a deleted scope's summary still names its company; its mark is cleared once, there
            for k, coll, f in (
                ("b", db.block_summaries, "block_id"),
                ("p", db.project_summaries, "project_id"),
                ("c", db.customer_summaries, "customer_id"),
            ):
                ids = [x for kk, x in gone if kk == k]
                if ids:
                    for d in await coll.find({f: {"$in": ids}}, {"_id": 0, f: 1, "company_id": 1}).to_list(None):
                        own[(k, d[f])] = d.get("company_id")
            log.info("[readmodels] marked scopes no longer exist, their marks are cleared once: %s", gone[:20])
    return own, {b["id"]: b["project_id"] for b in blks}


async def _flush_group(co, ps: set, bs: set, cs: set, proj_of: dict, todo: set, started: datetime):
    """One owner's marks, inside that owner's context (co None = no owner found: today's path in the caller's)."""
    held = set()
    try:
        if co in todo:
            held = await _state.lease(["all"])
            if not held:  # 5S S4: another copy is recomputing everything; keep the mark for the sweep
                await _state.persist(all_=True)
                return
            await recompute_all()
            todo.discard(co)
            if todo:  # CM rule 5: the "all" mark stays until every company is recomputed
                await _state.bump()
            else:
                await _state.clear({"all": True}, started)
            return
        ps = ps | {proj_of[b] for b in bs if b in proj_of}
        cos = {co} if co is not None and (ps or cs) else set()
        ps, bs, cs, cos, held, skipped_co = await _lease_scopes(ps, bs, cs, cos)
        from services import duty

        await duty.idle()
        t0 = duty.start()  # 3I: each refresh is one step; the worker's requests run between steps
        for bid in bs:
            await refresh_block(bid)
            t0 = await duty.breathe(t0)
        for pid in ps:
            await refresh_project(pid)
            t0 = await duty.breathe(t0)
        for cid in cs:
            await refresh_customer(cid)
            t0 = await duty.breathe(t0)
        if ps or bs or cs:
            await refresh_dashboards()
            await _state.clear({"projects": ps, "blocks": bs, "customers": cs}, started)
            await _invalidate_read_caches()
            t0 = await duty.breathe(t0)
        if ps or bs or cs:
            try:
                from services import trends as _trends

                if skipped_co:  # another copy holds a company's trends: leave our scopes marked so it is redone
                    raise _Busy
                # 3I: only the companies that own a touched project / customer (was every company on every write)
                await _trends.on_dirty(set(ps), set(cs), cos)
            except Exception as e:  # noqa: BLE001
                if not isinstance(e, _Busy):
                    __import__("logging").getLogger("kkt").exception("trends refresh")
                # 5S S4: the marks were already cleared above, so a failed trends refresh (e.g. a query timeout under
                # load) used to leave monthly buckets stale with nothing pending. Mark again: readers serve trends from
                # source meanwhile (shared_pending) and the sweep retries.
                for pid in ps:
                    await _state.persist(project_id=pid)
                for cu in cs:
                    await _state.persist(customer_id=cu)
    except Exception:
        log.exception("read model refresh failed")
    finally:
        await _state.release(held)


class _Busy(Exception):
    pass


async def _lease_scopes(ps: set, bs: set, cs: set, cos: set):
    """5S S4: lease every touched scope; one another copy is flushing right now stays marked (readers serve it from
    source) for the sweep. Returns the scopes this copy got, the companies, the held keys and the busy companies."""
    want = {f"b:{x}" for x in bs} | {f"p:{x}" for x in ps} | {f"c:{x}" for x in cs} | {f"co:{x}" for x in cos}
    held = await _state.lease(want)
    for k in want - held:
        kind, x = k.split(":", 1)
        if kind != "co":
            await _state.persist(**{{"b": "block_id", "p": "project_id", "c": "customer_id"}[kind]: x})
    got = lambda pfx, xs: {x for x in xs if f"{pfx}:{x}" in held}  # noqa: E731
    return got("p", ps), got("b", bs), got("c", cs), cos, held, {x for x in cos if f"co:{x}" not in held}


ENTITY_LOOKUP = {
    "payment": (db.payments, ("project_id", "block_id", "customer_id")),
    "booking": (db.bookings, ("project_id", "block_id", "customer_id")),
    "demand": (db.demands, ("project_id", "block_id", "customer_id")),
    "refund": (db.refunds, ("project_id", "block_id", "customer_id")),
    "flat": (db.flats, ("project_id", "block_id", None)),
    "block": (db.blocks, ("project_id", "id", None)),
    "project": (db.projects, ("id", None, None)),
    "customer": (db.customers, (None, None, "id")),
    "lead": (db.leads, ("project_id", None, "converted_customer_id")),
    "site_visit": (db.site_visits, ("project_id", None, "customer_id")),
    "service_request": (db.service_requests, ("project_id", "block_id", "customer_id")),
    "communication": (db.communications, (None, None, "customer_id")),
}


@bus.subscribe("entity.changed", "read_models")
async def _on_change(evt: dict):
    spec = ENTITY_LOOKUP.get(evt.get("entity_type"))
    if not spec or _ttl._NOISE.match(evt.get("action") or ""):  # 3I: reminders / letters / messages move no figure
        return
    coll, (pf, bf, cf) = spec
    doc = await coll.find_one(
        {"id": evt["entity_id"]},
        {"_id": 0, "project_id": 1, "block_id": 1, "customer_id": 1, "id": 1, "converted_customer_id": 1},
    )
    if not doc:
        return
    marks = {
        "project_id": doc.get(pf) if pf else None,
        "block_id": doc.get(bf) if bf else None,
        "customer_id": doc.get(cf) if cf else None,
    }
    await _state.persist(**marks)  # 3G: survives a crash and tells every replica a flush is pending
    mark_dirty(**marks)
    if evt.get("entity_type") in ("flat", "lead", "site_visit", "service_request"):
        mark_dirty(all_=False)  # counts on home come from the dashboard snapshot → flush recomputes it


# ---------- computations ----------
_money = money_snapshot  # kept name: read-model internals call _money


async def _units(match: dict) -> dict:
    rows = await db.flats.aggregate(
        [
            {"$match": {**match, "is_active": True}},
            {"$group": {"_id": "$status", "n": {"$sum": 1}, "value": {"$sum": {"$ifNull": ["$price", 0]}}}},
        ]
    ).to_list(None)
    by = {r["_id"]: r["n"] for r in rows}
    return {
        "by_status": by,
        "total": sum(by.values()),
        "inventory_value": sum(r["value"] for r in rows),
        "sold_value": sum(r["value"] for r in rows if r["_id"] in ("Booked", "Sold")),
        "available": by.get("Available", 0),
        "sold_pct": round(100 * sum(by.get(s, 0) for s in ("Booked", "Sold")) / max(sum(by.values()), 1), 1),
    }


async def refresh_block(block_id: str) -> dict | None:
    b = await db.blocks.find_one(
        {"id": block_id},
        {
            "_id": 0,
            "id": 1,
            "project_id": 1,
            "company_id": 1,
            "name": 1,
            "code": 1,
            "construction_percent": 1,
            "construction_stages": 1,
            "status": 1,
        },
    )
    if not b:
        await db.block_summaries.delete_one({"block_id": block_id})
        return None
    stages = b.get("construction_stages") or []
    done = [s for s in stages if s.get("status") == "Completed"]
    nxt = next((s for s in stages if s.get("status") != "Completed"), None)
    doc = {
        "block_id": block_id,
        "project_id": b["project_id"],
        "company_id": b["company_id"],
        "name": b["name"],
        "code": b["code"],
        "status": b.get("status"),
        "units": await _units({"block_id": block_id}),
        **await _money({"block_id": block_id}),
        "progress": {
            "percent": b.get("construction_percent", 0),
            "completed": len(done),
            "total": len(stages),
            "current_stage": done[-1]["name"] if done else None,
            "upcoming_stage": nxt["name"] if nxt else None,
        },
        "computed_at": now_iso(),
        "derived": True,
    }
    await db.block_summaries.update_one({"block_id": block_id}, {"$set": doc}, upsert=True)
    return doc


async def refresh_project(project_id: str) -> dict | None:
    p = await db.projects.find_one(
        {"id": project_id},
        {"_id": 0, "id": 1, "company_id": 1, "name": 1, "code": 1, "status": 1, "address": 1, "cover_image_url": 1},
    )
    if not p:
        await db.project_summaries.delete_one({"project_id": project_id})
        return None
    blocks = await db.block_summaries.find(
        {"project_id": project_id}, {"_id": 0, "block_id": 1, "name": 1, "progress": 1, "units": 1}
    ).to_list(None)
    today = clock.today().isoformat()
    doc = {
        "project_id": project_id,
        "company_id": p["company_id"],
        "name": p["name"],
        "code": p["code"],
        "status": p.get("status"),
        "city": (p.get("address") or {}).get("city"),
        "cover_image_url": p.get("cover_image_url"),
        "units": await _units({"project_id": project_id}),
        **await _money({"project_id": project_id}),
        "progress_pct": round(sum(b["progress"]["percent"] for b in blocks) / len(blocks), 1) if blocks else 0,
        "towers": len(blocks),
        "leads_open": await db.leads.count_documents(
            {"project_id": project_id, "status": {"$nin": ["Lost", "Converted"]}}
        ),
        "visits_upcoming": await db.site_visits.count_documents(
            {"project_id": project_id, "date": {"$gte": today}, "status": {"$in": ["Confirmed", "Rescheduled"]}}
        ),
        "blocks": [
            {
                "block_id": b["block_id"],
                "name": b["name"],
                "progress": b["progress"],
                "units": {"total": b["units"]["total"], "available": b["units"]["available"]},
            }
            for b in blocks
        ],
        "computed_at": now_iso(),
        "derived": True,
    }
    await db.project_summaries.update_one({"project_id": project_id}, {"$set": doc}, upsert=True)
    return doc


def engagement_score(
    last_contact: str | None, visits: int, brochures: int, replies: int, on_time_ratio: float | None, now: datetime
) -> int:
    """0–100: recency 30 · visits 20 · brochures 10 · replies 10 · payment punctuality 30 (documented in PRD)."""
    rec = 0
    if last_contact:
        days = (now - datetime.fromisoformat(last_contact.replace("Z", "+00:00"))).days
        rec = 30 if days <= 7 else 22 if days <= 30 else 12 if days <= 90 else 4
    pay = 15 if on_time_ratio is None else round(30 * on_time_ratio)
    return min(100, rec + min(20, visits * 10) + min(10, brochures * 5) + min(10, replies * 2) + pay)


async def refresh_customer(customer_id: str) -> dict | None:
    c = await db.customers.find_one(
        {"id": customer_id},
        {
            "_id": 0,
            "id": 1,
            "company_id": 1,
            "full_name": 1,
            "customer_code": 1,
            "phone": 1,
            "last_contacted_at": 1,
            "lifecycle_stage": 1,
        },
    )
    if not c:
        await db.customer_summaries.delete_one({"customer_id": customer_id})
        return None
    now = clock.now()
    bookings = await db.bookings.find(
        {"customer_id": customer_id}, {"_id": 0, "id": 1, "status": 1, "agreement_value_paise": 1, "summary": 1}
    ).to_list(None)
    bids = [b["id"] for b in bookings]
    money = await _money({"customer_id": customer_id})
    dem = await db.demands.find(
        {"booking_id": {"$in": bids}, "voided": {"$ne": True}, "status": "Paid"}, {"_id": 0, "due_date": 1, "id": 1}
    ).to_list(None)
    on_time = None
    if dem:
        last_pay = {}
        for p in await db.payments.find(
            {"booking_id": {"$in": bids}, "status": "Cleared"}, {"_id": 0, "payment_date": 1, "booking_id": 1}
        ).to_list(None):
            last_pay[p["booking_id"]] = max(last_pay.get(p["booking_id"], ""), p["payment_date"])
        on_time = sum(1 for d in dem if d["due_date"] >= min(last_pay.values(), default=d["due_date"])) / len(dem)
    leads = await db.leads.find(
        {"$or": [{"converted_customer_id": customer_id}, {"phone": c.get("phone")}]}, {"_id": 0, "id": 1, "status": 1}
    ).to_list(10)
    lids = [l["id"] for l in leads]
    visits = await db.site_visits.count_documents(
        {
            "$or": [{"customer_id": customer_id}, {"lead_id": {"$in": lids}}],
            "status": {"$in": ["Completed", "Confirmed", "Rescheduled"]},
        }
    )
    brochures = await db.brochure_downloads.count_documents({"lead_id": {"$in": lids}}) if lids else 0
    replies = await db.service_requests.count_documents({"customer_id": customer_id, "thread.by": "customer"})
    last_comm = await db.communications.find_one(
        {"customer_id": customer_id}, {"_id": 0, "happened_at": 1}, sort=[("happened_at", -1)]
    )
    last_contact = max(filter(None, [c.get("last_contacted_at"), (last_comm or {}).get("happened_at")]), default=None)
    statuses = {b["status"] for b in bookings}
    stage = (
        "Owner"
        if "Completed" in statuses
        else "Customer"
        if "Active" in statuses
        else "Prospect"
        if (visits or any(l["status"] not in ("New",) for l in leads))
        else "Lead"
    )
    score = engagement_score(last_contact, visits, brochures, replies, on_time, now)
    last_payment = (
        max((b.get("summary") or {}).get("last_payment_at") or "" for b in bookings) or None if bookings else None
    )
    doc = {
        "customer_id": customer_id,
        "company_id": c["company_id"],
        "full_name": c["full_name"],
        "customer_code": c["customer_code"],
        **money,
        "due_paise": money["outstanding"]["total_paise"],
        "advance_held_paise": money.get("advance_paise", 0),
        "overdue_paise": money["overdue"]["amount_paise"],
        "last_payment_at": last_payment,
        "engagement_score": score,
        "lifecycle_stage": stage,
        "visits": visits,
        "brochure_downloads": brochures,
        "last_contacted_at": last_contact,
        "computed_at": now_iso(),
        "derived": True,
    }
    await db.customer_summaries.update_one({"customer_id": customer_id}, {"$set": doc}, upsert=True)
    await db.customers.update_one({"id": customer_id}, {"$set": {"engagement_score": score, "lifecycle_stage": stage}})
    return doc


def scope_hash(scope: list[str] | None) -> str:
    return "*" if not scope or "*" in scope else hashlib.sha256(",".join(sorted(scope)).encode()).hexdigest()[:12]


async def refresh_dashboards():
    """One snapshot per (company, project scope) that has been requested recently."""
    for snap in await db.dashboard_snapshots.find({}, {"_id": 0, "company_id": 1, "scope_hash": 1, "scope": 1}).to_list(
        None
    ):
        await compute_dashboard(snap["company_id"], snap.get("scope"))


async def compute_dashboard(company_id: str, scope: list[str] | None) -> dict:
    pf = {} if not scope or "*" in scope else {"project_id": {"$in": scope}}
    lt = [
        x["id"]
        for x in await db.projects.find({"company_id": company_id, "load_test": True}, {"_id": 0, "id": 1}).to_list(
            None
        )
    ]  # Phase L: load-test projects never reach the dashboard
    projects = [
        p
        for p in await db.project_summaries.find({"company_id": company_id, **pf}, {"_id": 0}).to_list(None)
        if p["project_id"] not in lt
    ]
    today = clock.today().isoformat()
    payload = {
        "projects": projects,
        "totals": {
            "units": sum(p["units"]["total"] for p in projects),
            "available": sum(p["units"]["available"] for p in projects),
            "bookings": sum(p["bookings"] for p in projects),
            "agreement_paise": sum(p["agreement_paise"] for p in projects),
            "paid_paise": sum(p["paid_paise"] for p in projects),
            "collections_mtd_paise": sum(p["collections_mtd_paise"] for p in projects),
            "outstanding_paise": sum(p["outstanding"]["total_paise"] for p in projects),
            "overdue_paise": sum(p["overdue"]["amount_paise"] for p in projects),
            "overdue_count": sum(p["overdue"]["count"] for p in projects),
            "pending_cheques_paise": sum(p["pending_cheques_paise"] for p in projects),
            "advance_paise": sum(p.get("advance_paise", 0) for p in projects),
            "refunds_paid_paise": sum(p.get("refunds_paid_paise", 0) for p in projects),
        },
        "counts": {
            "projects": await db.projects.count_documents(
                {"company_id": company_id, **({"id": pf["project_id"]} if "project_id" in pf else {})}
            ),
            "leads_open": await db.leads.count_documents(
                {"company_id": company_id, **pf, "status": {"$nin": ["Lost", "Converted"]}}
            ),
            "visits_today": await db.site_visits.count_documents(
                {"company_id": company_id, **pf, "date": today, "status": {"$in": ["Confirmed", "Rescheduled"]}}
            ),
            "cheques_pending": await db.payments.count_documents({"company_id": company_id, **pf, "status": "Pending"}),
            "tickets_open": await db.service_requests.count_documents(
                {"company_id": company_id, **pf, "status": {"$nin": ["Resolved", "Closed"]}}
            ),
            "followups_due": await db.leads.count_documents(
                {
                    "company_id": company_id,
                    **pf,
                    "next_follow_up_at": {"$lte": clock.day_end_utc()},
                    "status": {"$nin": ["Lost", "Converted"]},
                }
            ),
        },
    }
    doc = {
        "company_id": company_id,
        "scope_hash": scope_hash(scope),
        "scope": scope,
        "payload": payload,
        "computed_at": now_iso(),
        "derived": True,
    }
    await db.dashboard_snapshots.update_one(
        {"company_id": company_id, "scope_hash": doc["scope_hash"]}, {"$set": doc}, upsert=True
    )
    return doc


async def get_dashboard(company_id: str, scope: list[str] | None) -> dict:
    if await _state.shared_pending():  # 3G: a write on any replica is not flushed yet → figures from source
        pf = {} if not scope or "*" in scope else {"id": {"$in": scope}}
        # tower progress / units feed the project summary; project_summaries feed the dashboard: recompute them first
        await asyncio.gather(*(refresh_block(bid) for bid in await _state.marked("blocks")))  # 3I: in parallel
        ps = await db.projects.find({"company_id": company_id, **pf}, {"_id": 0, "id": 1}).to_list(None)
        await asyncio.gather(*(refresh_project(p["id"]) for p in ps))
        return await compute_dashboard(company_id, scope)
    snap = await db.dashboard_snapshots.find_one(
        {"company_id": company_id, "scope_hash": scope_hash(scope)}, {"_id": 0}
    )
    if snap and (snap.get("computed_at") or "") >= clock.day_start_utc():
        return snap
    # 3I: a new business day moves overdue / today figures — summaries computed on an earlier day are refreshed first
    pf = {} if not scope or "*" in scope else {"project_id": {"$in": scope}}
    old = await db.project_summaries.find(
        {"company_id": company_id, **pf, "computed_at": {"$lt": clock.day_start_utc()}}, {"_id": 0, "project_id": 1}
    ).to_list(None)
    await asyncio.gather(*(refresh_project(p["project_id"]) for p in old))
    return await compute_dashboard(company_id, scope)


async def recompute_all() -> dict:
    t0 = clock.now()
    bl = pr = cu = 0  # Phase J.2: stream ids, never materialise collections
    async for b in db.blocks.find({}, {"_id": 0, "id": 1}).batch_size(500):
        await refresh_block(b["id"])
        bl += 1
    async for p in db.projects.find({}, {"_id": 0, "id": 1}).batch_size(500):
        await refresh_project(p["id"])
        pr += 1
    async for c in db.customers.find({}, {"_id": 0, "id": 1}).batch_size(500):
        await refresh_customer(c["id"])
        cu += 1
    await refresh_dashboards()
    # monthly_buckets are a read model too: a flush lost before 3G (G-07) left them stale until this repair
    from core import company_scope as cs
    from services import trends as _trends

    cos = {c for c in await db.companies.distinct("id") if cs.mine(c)}  # MC2: only the context company's trends
    pids = set(await db.projects.distinct("id"))
    await _trends.on_dirty(pids, set(), cos)
    out = {"blocks": bl, "projects": pr, "customers": cu, "trend_scopes": len(cos) + len(pids)}
    out["ms"] = int((clock.now() - t0).total_seconds() * 1000)
    await db.settings.update_one({"key": "read_models_v1"}, {"$set": {"value": now_iso()}}, upsert=True)
    return out


async def _reconcile_letters():
    from services import letter_queue

    auto_register = importlib.import_module("services.documents").auto_register  # lazy, as in dues_engine
    return await letter_queue.reconcile(auto_register)


async def _sweep_once():
    """One company's sweep (MC1: runs inside that company's context)."""
    await timed_job("read_model_flush", flush)
    await timed_job("outbox_reconcile", reconcile_outbox)
    await timed_job("letter_reconcile", _reconcile_letters)
    for p in await db.project_summaries.find(
        {"computed_at": {"$lt": (clock.now() - timedelta(minutes=10)).isoformat()}}, {"_id": 0, "project_id": 1}
    ).to_list(50):
        await refresh_project(p["project_id"])
    await refresh_dashboards()


async def sweep_loop():
    while True:
        await asyncio.sleep(60)
        try:
            stale = now_iso()
            await _state.load_shared(older_than_s=DEBOUNCE_S + 3)  # marks of a crashed process / another replica
            await importlib.import_module("services.company_home").each_company("read_model_sweep", _sweep_once)
            log.debug("[readmodels] sweep ok %s", stale)
        except Exception:
            log.exception("read model sweep failed")
