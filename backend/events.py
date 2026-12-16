import asyncio

"""Canonical event bus + outbox (Phase G).

Every write calls `write_audit(...)` → `bus.publish("entity.changed", evt)`. The audit row *is* the outbox: it is inserted first,
then every registered subscriber runs; each one is recorded in `audit_logs.propagated` {name: iso|"ERR: ..."} and
`propagated_complete` is set. The reconciliation sweep replays rows that are incomplete (idempotent handlers)."""

import logging
from collections import defaultdict
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime

from core.money import money_snapshot as _money
from core.timing import span
from core.types import new_id, now_iso
from db import db
from event_registry import spec_for
from services import clock
from services.audit_diff import action_kind, changed_fields, mask, module_name, record_label

logger = logging.getLogger("kkt.events")


class EventBus:
    def __init__(self):
        self._subs: dict[str, list[tuple[str, Callable[[dict], Awaitable[None]]]]] = defaultdict(list)

    def subscribe(self, topic: str, name: str | None = None):
        def deco(handler):
            self._subs[topic].append((name or handler.__name__, handler))
            return handler

        return deco

    def handlers(self, topic: str):
        return self._subs.get(topic, []) + self._subs.get("*", [])

    async def publish(self, topic: str, payload: dict):
        evt = {"topic": topic, **payload}
        evt["spec"] = spec_for(evt.get("action"), evt.get("entity_type"))
        audit_id = None
        if topic == "entity.changed":
            audit_id = await _insert_audit(evt)
            evt["audit_id"] = audit_id
        propagated = await self._run(evt)
        if audit_id:
            await db.audit_logs.update_one(
                {"id": audit_id}, {"$set": {"propagated": propagated, "propagated_complete": _complete(propagated)}}
            )
        return audit_id

    async def _run(self, evt: dict) -> dict:
        out = {}
        for name, h in self.handlers(evt["topic"]):
            try:
                with span(f"ev_{name}"):
                    await h(evt)
                out[name] = now_iso()
            except Exception as e:  # noqa: BLE001
                logger.exception("event handler %s failed for %s", name, evt.get("action"))
                out[name] = f"ERR: {type(e).__name__}: {e}"[:200]
        return out

    async def replay(self, audit_doc: dict) -> dict:
        """Re-run all subscribers for an outbox row (idempotent). Used by the reconciliation sweep and tests."""
        evt = {
            "topic": "entity.changed",
            "actor": {
                "id": audit_doc.get("actor_id"),
                "name": audit_doc.get("actor_name"),
                "company_id": audit_doc.get("company_id"),
            },
            "action": audit_doc["action"],
            "entity_type": audit_doc["entity_type"],
            "entity_id": audit_doc["entity_id"],
            "before": audit_doc.get("before"),
            "after": audit_doc.get("after"),
            "company_id": audit_doc.get("company_id"),
            "audit_id": audit_doc["id"],
            "replay": True,
        }
        evt["spec"] = spec_for(evt["action"], evt["entity_type"])
        propagated = await self._run(evt)
        await db.audit_logs.update_one(
            {"id": audit_doc["id"]},
            {
                "$set": {
                    "propagated": propagated,
                    "propagated_complete": _complete(propagated),
                    "replayed_at": now_iso(),
                }
            },
        )
        return propagated


def _complete(propagated: dict) -> bool:
    return all(not str(v).startswith("ERR") for v in propagated.values())


bus = EventBus()


async def _insert_audit(evt: dict) -> str:
    actor = evt.get("actor")
    before, after = mask(evt.get("before")), mask(evt.get("after"))
    doc = {
        "id": new_id(),
        "company_id": evt.get("company_id"),
        "actor_id": actor["id"] if actor else "system",
        "actor_name": (actor.get("name") or "System") if actor else "System",
        "user_id": actor["id"] if actor else None,
        "user_name": (actor.get("name") or "System") if actor else "System",
        "actor_type": "user" if actor and actor.get("id") else "system",
        "action": evt["action"],
        "action_kind": action_kind(evt["action"]),
        "module_name": module_name(evt["entity_type"]),
        "entity_type": evt["entity_type"],
        "entity_id": evt["entity_id"],
        "record_label": record_label(before, after),
        "before": before,
        "after": after,
        "changed_fields": changed_fields(before, after),
        "ip": evt.get("ip", ""),
        "user_agent": evt.get("user_agent"),
        "request_id": evt.get("request_id"),
        **({"as_of": evt["as_of"], "recorded_at": datetime.now(UTC).isoformat()} if evt.get("as_of") else {}),
        "created_at": now_iso(),
        "event": evt["spec"]["event"],
        "surfaces": evt["spec"]["surfaces"],
        "propagated": {},
        "propagated_complete": False,
    }
    await db.audit_logs.insert_one(doc)
    from services import stamps, ttlcache

    if not ttlcache._NOISE.match(evt["action"]):
        await stamps.bump(evt.get("company_id"), evt["action"])  # 3I: per-domain report data versions
    return doc["id"]


@bus.subscribe("entity.changed", "roles_version")
async def roles_version_bump(evt: dict):
    if evt["entity_type"] in ("role", "user"):
        await db.settings.update_one({"key": "roles_version"}, {"$inc": {"value": 1}}, upsert=True)
        from services import rbac

        rbac.invalidate()


MONEY_ENTITIES = {"payment", "booking", "demand", "refund", "flat", "block"}


_CORE_PROJ = {
    "_id": 0,
    "summary": 1,
    "status": 1,
    "customer_id": 1,
    "flat_id": 1,
    "block_id": 1,
    "project_id": 1,
    "cash_agreed_paise": 1,
    "account_agreed_paise": 1,
    "agreement_value_paise": 1,
    "flat_snapshot.flat_number": 1,
}


def _core_of(b: dict, rows: int, last_due) -> dict:
    """The booking's own money rows (booking summary + ledger) — cheap, read at commit for the REQ-111 snapshot."""
    sm = b.get("summary") or {}
    return {
        "bookings": {
            "status": b["status"],
            "unit": (b.get("flat_snapshot") or {}).get("flat_number"),
            "agreement_paise": b.get("agreement_value_paise"),
            "cash_raised_paise": sm.get("cash_order_raised_paise"),
            "cash_paid_paise": sm.get("cash_paid_paise"),
            "account_raised_paise": sm.get("account_order_raised_paise"),
            "account_paid_paise": sm.get("account_paid_paise"),
            "other_demanded_paise": sm.get("other_charges_demanded_paise"),
            "other_paid_paise": sm.get("other_charges_paid_paise"),
            "outstanding_paise": sm.get("outstanding_paise"),
            "advance_paise": sm.get("advance_paise"),
            "pending_cheques_paise": sm.get("pending_cheques_paise"),
        },
        "ledgers": {"rows": rows, "last_due_paise": last_due},
    }


async def _ledger_heads(booking_ids: list[str]) -> dict:
    """booking_id → (ledger rows, latest total due), one aggregate for any number of bookings."""
    got = await db.ledger_entries.aggregate(
        [
            {"$match": {"booking_id": {"$in": booking_ids}}},
            {"$sort": {"booking_id": 1, "seq": -1}},
            {"$group": {"_id": "$booking_id", "n": {"$sum": 1}, "last": {"$first": "$total_due_paise"}}},
        ]
    ).to_list(None)
    return {g["_id"]: (g["n"], g["last"]) for g in got}


async def _core_rows(b: dict, booking_id: str) -> dict:
    n, last = (await _ledger_heads([booking_id])).get(booking_id, (0, None))
    return _core_of(b, n, last)


async def _prev_snapshot(company_id: str, ctx: dict, audit_ids: list[str], first_at: str | None) -> dict | None:
    """ "before" = the latest snapshot in the same context (booking, else flat/project) committed BEFORE these entries."""
    key = "booking_id" if ctx["booking_id"] else "flat_id" if ctx["flat_id"] else "project_id"
    prev_q = {"company_id": company_id, "snapshot": {"$exists": True}, "id": {"$nin": audit_ids}}
    prev_q[f"snapshot_ctx.{key}"] = ctx[key]
    if first_at:
        prev_q["created_at"] = {"$lt": first_at}
    # 3I: hinted — the planner may otherwise walk every company audit row via (company_id, created_at)
    prev = (
        await db.audit_logs.find(prev_q, {"_id": 0, "snapshot": 1})
        .sort("created_at", -1)
        .hint([(f"snapshot_ctx.{key}", 1), ("created_at", -1)])
        .limit(1)
        .to_list(1)
    )
    return prev[0]["snapshot"] if prev else None


async def capture_cores(entries: list[tuple[tuple[str, dict], list[str]]]) -> None:
    """3J (root): every booking's money rows are read at commit, before the response (one read for all bookings of the
    request), so the before/after figures are exact whatever the after-commit lane's lag; aggregates land after."""
    bids = list({ctx["booking_id"] for (_, ctx), _ids in entries})
    ids = [i for _arg, items in entries for i in items]
    books, heads, made = await asyncio.gather(
        db.bookings.find({"id": {"$in": bids}}, {**_CORE_PROJ, "id": 1}).to_list(None),
        _ledger_heads(bids),
        db.audit_logs.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "created_at": 1}).to_list(None),
    )
    by_b = {b["id"]: b for b in books}
    at = {r["id"]: r["created_at"] for r in made}

    async def one(company_id: str, ctx: dict, items: list[str]):
        b = by_b.get(ctx["booking_id"])
        c = _core_of(b, *heads.get(b["id"], (0, None))) if b else {}
        prev = await _prev_snapshot(company_id, ctx, items, min((at[i] for i in items if i in at), default=None))
        await db.audit_logs.update_many(
            {"id": {"$in": items}, "snapshot": {"$exists": False}},
            {
                "$set": {
                    "snapshot": c,
                    "snapshot_core": c,
                    "snapshot_ctx": ctx,
                    "snapshot_before": prev,
                    "snapshot_partial": True,
                }
            },
        )

    await asyncio.gather(*(one(co, ctx, items) for (co, ctx), items in entries))


async def surface_snapshot(
    company_id: str, booking_id: str | None, flat_id: str | None, project_id: str | None, day: str
) -> dict:
    """Values of every money/status surface a booking-context entry can move. Cheap raw aggregates (never read models, which lag)."""
    from datetime import date as _d

    from services import duty

    t0 = duty.start()  # 3I: after-commit work — rests between the money passes so requests on this worker go first
    snap = {}
    if booking_id:
        b = await db.bookings.find_one({"id": booking_id}, _CORE_PROJ)
        if b:
            snap |= await _core_rows(b, booking_id)
            dem = await db.demands.aggregate(
                [
                    {"$match": {"booking_id": booking_id, "voided": {"$ne": True}}},
                    {
                        "$group": {
                            "_id": "$status",
                            "n": {"$sum": 1},
                            "bal": {"$sum": {"$subtract": ["$total_demand_paise", {"$ifNull": ["$paid_paise", 0]}]}},
                        }
                    },
                ]
            ).to_list(None)
            snap["demands"] = {f"{d['_id']}_count": d["n"] for d in dem} | {
                "open_balance_paise": sum(d["bal"] for d in dem if d["_id"] in ("Open", "Partially Paid"))
            }
            cm = await _money({"customer_id": b["customer_id"]})
            t0 = await duty.breathe(t0)
            snap["customer360"] = {
                "paid_paise": cm["paid_paise"],
                "outstanding_paise": cm["outstanding"]["total_paise"],
                "overdue_paise": cm["overdue"]["amount_paise"],
                "advance_paise": cm["advance_paise"],
            }
            flat_id, project_id = flat_id or b["flat_id"], project_id or b["project_id"]
            bl = await db.flats.aggregate(
                [{"$match": {"block_id": b["block_id"]}}, {"$group": {"_id": "$status", "n": {"$sum": 1}}}]
            ).to_list(None)
            snap["blocks"] = {x["_id"]: x["n"] for x in bl}
            snap["refunds"] = {
                "pending_paise": sum(
                    r["amount_paise"]
                    for r in await db.refunds.find(
                        {"booking_id": booking_id, "status": "Pending"}, {"_id": 0, "amount_paise": 1}
                    ).to_list(20)
                ),
                "paid_paise": sum(
                    r["amount_paise"]
                    for r in await db.refunds.find(
                        {"booking_id": booking_id, "status": "Paid"}, {"_id": 0, "amount_paise": 1}
                    ).to_list(20)
                ),
            }
    if flat_id:
        f = await db.flats.find_one({"id": flat_id}, {"_id": 0, "status": 1, "flat_number": 1})
        if f:
            snap["inventory"] = {"unit": f["flat_number"], "status": f["status"]}
    if project_id:
        pm = await _money({"project_id": project_id})
        t0 = await duty.breathe(t0)
        snap["projects"] = {
            "collected_paise": pm["collections_total_paise"],
            "outstanding_paise": pm["outstanding"]["total_paise"],
            "overdue_paise": pm["overdue"]["amount_paise"],
            "advance_paise": pm["advance_paise"],
        }
    hm = await _money({"company_id": company_id}, lite=True)  # Home reads totals only (no overdue / ageing)
    t0 = await duty.breathe(t0)
    snap["home"] = {
        "outstanding_paise": hm["outstanding"]["total_paise"],
        "collections_mtd_paise": hm["collections_mtd_paise"],
        "advance_paise": hm["advance_paise"],
        "pending_cheques_paise": hm["pending_cheques_paise"],
    }
    rz = await db.payments.aggregate(
        [
            {"$match": {"company_id": company_id, "payment_date": day, "status": {"$in": ["Cleared", "Pending"]}}},
            {"$group": {"_id": "$status", "s": {"$sum": "$amount_paise"}, "n": {"$sum": 1}}},
        ]
    ).to_list(None)
    snap["roznamcha"] = (
        {"date": day} | {f"{r['_id'].lower()}_paise": r["s"] for r in rz} | {"receipts": sum(r["n"] for r in rz)}
    )
    snap["notifications"] = {
        "total": await db.notifications.count_documents({"company_id": company_id, "withdrawn": {"$ne": True}})
    }
    _ = _d
    return snap


@bus.subscribe("entity.changed", "surface_snapshot")
async def snapshot_subscriber(evt: dict):
    if evt.get("entity_type") not in MONEY_ENTITIES or evt.get("replay") or not evt.get("audit_id"):
        return
    et, eid = evt["entity_type"], evt["entity_id"]
    ctx = {"booking_id": None, "flat_id": None, "project_id": None}
    if et == "booking":
        ctx["booking_id"] = eid
    elif et in ("payment", "demand", "refund"):
        d = await getattr(db, et + "s").find_one({"id": eid}, {"_id": 0, "booking_id": 1})
        ctx["booking_id"] = (d or {}).get("booking_id")
    elif et == "flat":
        f = await db.flats.find_one({"id": eid}, {"_id": 0, "project_id": 1, "booking_id": 1})
        ctx.update(
            {"flat_id": eid, "project_id": (f or {}).get("project_id"), "booking_id": (f or {}).get("booking_id")}
        )
    elif et == "block":
        bl = await db.blocks.find_one({"id": eid}, {"_id": 0, "project_id": 1})
        ctx["project_id"] = (bl or {}).get("project_id")
    after = evt.get("after") or {}
    day = (
        clock.day_of(after.get("payment_date") or after.get("paid_date") or evt.get("created_at")) or clock.today_iso()
    )
    company_id = evt["company_id"]

    async def write(audit_ids: list[str]):
        # REQ-111: entries of one request in the same context share one after-commit snapshot (before = before the request)
        import time

        from services import after_commit as _ac

        lane, t_snap = dict(_ac.TIMING.get() or {}), time.perf_counter()
        snap = await surface_snapshot(company_id, ctx["booking_id"], ctx["flat_id"], ctx["project_id"], day)
        t_done = time.perf_counter()
        timing = {  # 3J diagnostics: how long after the response the figures were read, and what it waited behind
            "lane_wait_ms": round((lane.get("locked", t_snap) - lane.get("spawned", t_snap)) * 1000),
            "idle_wait_ms": round((lane.get("idle_done", t_snap) - lane.get("locked", t_snap)) * 1000),
            "queued_behind": lane.get("behind"),
            "read_at_ms": round((t_snap - lane.get("spawned", t_snap)) * 1000),
            "snapshot_ms": round((t_done - t_snap) * 1000),
            "inflight": __import__("services.duty", fromlist=["INFLIGHT"]).INFLIGHT[0],
            "written_at": clock.now().isoformat(),
        }
        # one aggregate read may serve several requests (coalesced lane); each request keeps its own commit-time money rows,
        # and its "before" is the request just ahead of it
        rows = (
            await db.audit_logs.find(
                {"id": {"$in": audit_ids}}, {"_id": 0, "id": 1, "snapshot_core": 1, "created_at": 1}
            )
            .sort("created_at", 1)
            .to_list(None)
        )
        groups: list[list[dict]] = []
        for r in rows:  # consecutive entries with the same commit-time money rows = one request's entries
            if groups and groups[-1][0].get("snapshot_core") == r.get("snapshot_core"):
                groups[-1].append(r)
            else:
                groups.append([r])
        before = await _prev_snapshot(company_id, ctx, audit_ids, rows[0]["created_at"] if rows else None)
        for g in groups:
            after = snap | (g[0].get("snapshot_core") or {})
            await db.audit_logs.update_many(
                {"id": {"$in": [r["id"] for r in g]}},
                {
                    "$set": {
                        "snapshot": after,
                        "snapshot_ctx": ctx,
                        "snapshot_before": before,
                        "snapshot_timing": timing | {"shared_by": len(groups)},
                        "snapshot_partial": False,
                    }
                },
            )
            before = after

    if ctx["booking_id"]:
        write.core, write.core_arg = capture_cores, (company_id, ctx)

    from services import after_commit

    await after_commit.defer(("snapshot", ctx["booking_id"], ctx["flat_id"], ctx["project_id"]), write, evt["audit_id"])


async def reconcile_outbox(max_age_s: int = 60, limit: int = 200) -> dict:
    """Replay incomplete outbox rows older than max_age_s. Returns health counters (also exposed in /api/admin/ops)."""
    from datetime import timedelta

    cutoff = (datetime.now(UTC) - timedelta(seconds=max_age_s)).isoformat()
    rows = (
        await db.audit_logs.find({"propagated_complete": False, **written_before(cutoff)}, {"_id": 0})
        .sort("created_at", 1)
        .limit(limit)
        .to_list(None)
    )
    for r in rows:
        await bus.replay(r)
    await db.settings.update_one({"key": "outbox_last_sweep"}, {"$set": {"value": now_iso()}}, upsert=True)
    return {**await outbox_health(), "replayed": len(rows)}


def written_before(cutoff: str) -> dict:
    """Rows written (wall clock) before cutoff; a row saved under a seeder/test as-of carries its real write time."""
    return {
        "$or": [
            {"recorded_at": {"$lt": cutoff}},
            {"recorded_at": {"$exists": False}, "created_at": {"$lt": cutoff}},
        ]
    }


async def outbox_health() -> dict:
    unprop = await db.audit_logs.count_documents({"propagated_complete": False})
    oldest = await db.audit_logs.aggregate(
        [
            {"$match": {"propagated_complete": False}},
            {"$group": {"_id": None, "t": {"$min": {"$ifNull": ["$recorded_at", "$created_at"]}}}},
        ]
    ).to_list(1)
    lag = 0
    if oldest and oldest[0]["t"]:
        lag = round((datetime.now(UTC) - datetime.fromisoformat(oldest[0]["t"])).total_seconds())
    last = await db.settings.find_one({"key": "outbox_last_sweep"}, {"_id": 0, "value": 1})
    return {"unpropagated": unprop, "lag_s": lag, "last_sweep": (last or {}).get("value"), "checked_at": now_iso()}
