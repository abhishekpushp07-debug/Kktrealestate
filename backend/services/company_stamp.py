"""MC1b (REQ-1002…1006): mark every business row with its company. Runs once, in the background, on the leader:
1. make and verify a backup (full backup on the live / preview database, a verified local dump on lab copies);
2. switch on stamping of new rows (the cutover);
3. collection by collection: add the home company to rows without one (company field only, in small batches),
   then verify 0 rows lack it and the money digest is identical → `scope_modes.verified`;
4. a watermark makes every later run a no-op. A failed collection stays in observe and shows red on System Health.
Append-only audit rows from before the cutover are not rewritten: they are read as the home company's (decision)."""

import asyncio
import logging
import os
import time
from datetime import UTC, datetime

from core import company_scope as cs
from db import _db_raw, db
from services import answer_cache as _AC
from services import company_home

log = logging.getLogger("kkt.stamp")
VERSION = 1
SETTLE_S = float(os.environ.get("MC1_STAMP_SETTLE_S", "12"))
SKIP = cs.AUDIT  # pre-cutover audit rows are read as the home company's, never rewritten
ONLY = {"settings": {"key": {"$in": sorted(cs.COMPANY_SETTINGS)}}}  # platform setting keys stay platform-wide
STATE: dict = {"state": "idle"}


def stamped_collections(existing: set[str]) -> list[str]:
    return sorted((cs.SCOPED - SKIP) & existing)


async def money_digest(coll: str) -> dict:
    """Count + the sum of every top-level money field (*_paise, amount*) — field-only stamping must not move it."""
    pipe = [
        {"$project": {"kv": {"$objectToArray": "$$ROOT"}}},
        {"$unwind": "$kv"},
        {"$match": {"kv.v": {"$type": ["int", "long", "double", "decimal"]},
                    "$or": [{"kv.k": {"$regex": "_paise$"}}, {"kv.k": {"$regex": "^amount"}}]}},
        {"$group": {"_id": "$kv.k", "s": {"$sum": "$kv.v"}}},
    ]  # fmt: skip
    rows = await _db_raw[coll].aggregate(pipe, allowDiskUse=True).to_list(None)
    return {"count": await _db_raw[coll].count_documents({}), **{r["_id"]: r["s"] for r in rows}}


async def stamp_one(coll: str, home: str, batch: int = 1000, pause: float = 0.02, fail: bool = False) -> dict:
    c = _db_raw[coll]  # the explicit escape hatch: company field only (ledger rows stay append-only otherwise)
    t0 = time.perf_counter()
    q = {"company_id": None, **ONLY.get(coll, {})}
    superseded = 0
    if coll == "settings":  # a key made per-company later: the company's own row is newer than the old platform row
        have = await c.distinct("key", {"company_id": home, **ONLY["settings"]})
        superseded = (await c.delete_many({"company_id": None, "key": {"$in": have}})).deleted_count if have else 0
    missing = await c.count_documents(q)
    before = await money_digest(coll) if missing else None
    stamped = 0
    while missing:
        ids = [d["_id"] async for d in c.find(q, {"_id": 1}).limit(batch)]
        if not ids:
            break
        r = await c.update_many({"_id": {"$in": ids}, "company_id": None}, {"$set": {"company_id": home}})
        stamped += r.modified_count
        if not r.modified_count:
            break
        await asyncio.sleep(pause)
    if stamped or superseded:
        await _AC.bump()  # BKA3d: a raw write moves the owner app's answer-cache version too
    after_missing = await c.count_documents(q)
    money_ok = before is None or await money_digest(coll) == before
    ok = after_missing == 0 and money_ok and not fail
    return {"collection": coll, "missing_before": missing, "stamped": stamped, "missing_after": after_missing,
            **({"superseded": superseded} if superseded else {}),
            "money_identical": money_ok, "verified": ok, "took_s": round(time.perf_counter() - t0, 2)}  # fmt: skip


async def verify_audit(coll: str, cutover: str, home: str | None = None) -> dict:
    """Audit rows: every row since the cutover carries the company — one an older build wrote company-less after the
    cutover (a release published before MC1 shipped) is stamped like any row; older company-less rows are counted,
    not changed (read as the home company)."""
    c = _db_raw[coll]
    q = {"company_id": None, "created_at": {"$gte": cutover}}
    stamped = (await c.update_many(q, {"$set": {"company_id": home}})).modified_count if home else 0
    if stamped:
        await _AC.bump()  # BKA3d
    after = await c.count_documents(q)
    pre = await c.count_documents({"company_id": None, "created_at": {"$lt": cutover}})
    return {"collection": coll, "missing_after": after, "pre_cutover_company_less": pre, "verified": after == 0,
            "stamped": stamped, "money_identical": True}  # fmt: skip


async def gaps() -> dict:
    """MC1d: company-less rows written after the run — an older build served this database in between (e.g. a
    release published before MC1 shipped). collection → rows; the step then runs again (backup first)."""
    with cs.platform("MC1b company stamping"):
        existing = set(await _db_raw.list_collection_names())
        out = {}
        for coll in sorted(set(stamped_collections(existing)) | (cs.AUDIT & existing)):
            n = await company_home.missing_now(coll)
            if n > 0:
                out[coll] = n
    return out


async def _reopen(found: dict) -> None:
    """A collection with rows the lock would hide goes back to observe until the step has stamped them."""
    for coll in found:
        if cs.MODES.get(coll) == "enforce":
            await company_home.set_mode(coll, "observe", "auto")
    log.warning("MC1 stamping: company-less rows since the last run %s — stamping again", found)


async def _record(res: dict) -> None:
    await db.scope_modes.update_one(
        {"collection": res["collection"]},
        {"$set": {"verified": res["verified"], "missing": res["missing_after"], "stamp": res,
                  "checked_at": datetime.now(UTC).isoformat()}},
        upsert=True,
    )  # fmt: skip


async def local_backup() -> dict:
    """Lab copies: a verified local dump (same bytes as the backup's dump; sha + per-collection counts checked)."""
    from services import backup_offsite, backup_py

    rid = f"mc1-{os.environ['DB_NAME']}"
    d = await asyncio.to_thread(backup_offsite.child, "dump", rid)
    keep = f"/tmp/mc1_stamp_backup_{os.environ['DB_NAME']}.bson.gz"
    os.replace(d["path"], keep)
    want = {c: n for c, n in d["counts"].items() if n}  # an empty collection writes no frame
    got = {c: n for c, n in (await asyncio.to_thread(backup_py.frame_counts, keep)).items() if n}
    ok = (await asyncio.to_thread(backup_py._sha_file, keep)) == d["sha256"] and got == want
    return {"verified": ok, "kind": "local", "path": keep, "total": sum(d["counts"].values()), "sha256": d["sha256"]}


async def full_backup() -> dict:
    from services import backup_py

    doc = await backup_py.run("before MC1 company stamping")
    return {"verified": bool(doc.get("verified")), "kind": "full", "id": doc.get("id"), "reason": doc.get("reason")}


def backup_kind() -> str:
    if os.environ.get("MC1_STAMP_BACKUP") in ("full", "local"):
        return os.environ["MC1_STAMP_BACKUP"]
    full = os.environ.get("BACKUP_ENABLED", "1") == "1" and os.environ.get("KKT_STORAGE_GUARD") != "1"
    return "full" if full else "local"


async def run(backup=None, batch: int = 1000, pause: float = 0.02, fail: set[str] | None = None) -> dict:
    """Idempotent. Returns the per-collection report (also kept in platform_settings mc1_stamp)."""
    with cs.platform("MC1b company stamping"):
        home = await company_home.home_company_id()
        if not home:
            return {"state": "no company"}
        wm = ((await db.platform_settings.find_one({"key": "mc1_stamp"}, {"_id": 0, "value": 1})) or {}).get("value")
        found = await gaps() if wm and wm.get("state") == "done" else {}
        if wm and wm.get("state") == "done" and wm.get("version") == VERSION and not fail and not found:
            STATE.update(wm)
            return {**wm, "skipped": "watermark", "enforced_now": await company_home.auto_enforce()}
        if found:
            await _reopen(found)
        STATE.update(state="backup", started_at=datetime.now(UTC).isoformat())
        b = await (backup or (full_backup if backup_kind() == "full" else local_backup))()
        if not b.get("verified"):
            out = {"state": "backup failed", "backup": b, "at": datetime.now(UTC).isoformat(), "version": VERSION}
            await db.platform_settings.update_one({"key": "mc1_stamp"}, {"$set": {"value": out}}, upsert=True)
            STATE.update(out)
            log.error("MC1 stamping not started: the backup was not verified (%s)", b)
            return out
        cutover = (wm or {}).get("cutover")
        if not cutover:
            await db.platform_settings.update_one({"key": "mc1_stamping"}, {"$set": {"value": True}}, upsert=True)
            await company_home.refresh_modes()  # new rows carry the company from here on (REQ-1005)
            await asyncio.sleep(SETTLE_S)  # every other process picks the switch up (5 s refresh)
            cutover = datetime.now(UTC).isoformat()
            await db.platform_settings.update_one({"key": "mc1_stamping"}, {"$set": {"cutover": cutover}})
        STATE.update(state="stamping", cutover=cutover)
        t0 = time.perf_counter()
        existing = set(await _db_raw.list_collection_names())
        results = []
        for coll in stamped_collections(existing):
            STATE["collection"] = coll
            try:
                res = await stamp_one(coll, home, batch, pause, coll in (fail or ()))
            except Exception as e:  # noqa: BLE001 — that collection stays in observe; the others go on
                log.exception("stamping %s failed", coll)
                res = {
                    "collection": coll,
                    "verified": False,
                    "missing_after": -1,
                    "error": f"{type(e).__name__}: {e}"[:200],
                }
            await _record(res)
            results.append(res)
        for coll in sorted(cs.AUDIT & existing):
            res = await verify_audit(coll, cutover, home)
            if coll in (fail or ()):
                res["verified"] = False
            await _record(res)
            results.append(res)
        for coll in sorted(cs.SCOPED - SKIP - existing):  # no rows yet: nothing lacks a company
            await _record({"collection": coll, "verified": True, "missing_after": 0, "stamped": 0, "absent": True})
        failed = [r["collection"] for r in results if not r["verified"]]
        out = {"state": "done" if not failed else "partial", "version": VERSION, "cutover": cutover, "backup": b,
               "at": datetime.now(UTC).isoformat(), "took_s": round(time.perf_counter() - t0, 2), "failed": failed,
               "stamped": sum(r.get("stamped") or 0 for r in results), "gaps_found": found,
               "collections": len(results)}  # fmt: skip
        await db.platform_settings.update_one({"key": "mc1_stamp"}, {"$set": {"value": out}}, upsert=True)
        out["enforced_now"] = await company_home.auto_enforce()  # MC1d: verified collections lock
        STATE.update(out)
        log.info("MC1 stamping %s: %s rows stamped, failed=%s", out["state"], out["stamped"], failed)
        return {**out, "results": results}


async def after_boot(startup: dict) -> None:
    """REQ-1006: once after a deploy, on the leader, in the background, after start-up — never blocks boot."""
    if os.environ.get("MC1_STAMP", "auto") == "off":
        return
    from services.leader import try_acquire

    for _ in range(720):  # up to an hour for start-up to finish
        if startup.get("done"):
            break
        await asyncio.sleep(5)
    while True:  # another process may hold the lease (or die holding it): retry until the run is done
        with cs.platform("MC1b company stamping"):
            wm = ((await db.platform_settings.find_one({"key": "mc1_stamp"}, {"_id": 0, "value": 1})) or {}).get(
                "value"
            )
        if wm and wm.get("state") == "done" and wm.get("version") == VERSION:
            found = await gaps()
            if not found:
                with cs.use_company(None, "job:mc1_stamp"):
                    await run()  # watermark: only the verified collections' lock step
                return
            await _reopen(found)  # at once, on every process's boot: nothing stays hidden while the step re-runs
        try:
            leader, _ = await try_acquire("mc1_stamp")
        except Exception:  # noqa: BLE001
            leader = False
        if leader:
            break
        await asyncio.sleep(60)

    async def renew():
        while True:
            await asyncio.sleep(20)
            await try_acquire("mc1_stamp")

    keep = asyncio.create_task(renew())
    try:
        with cs.use_company(None, "job:mc1_stamp"):
            await run()
    except Exception:  # noqa: BLE001
        log.exception("MC1 stamping failed — every collection stays in observe")
        STATE.update(state="failed")
    finally:
        keep.cancel()


SWEEP_S = float(os.environ.get("MC1_SWEEP_S", "300"))  # 0 = off
SWEEP: dict = {"runs": 0}


async def sweep_once() -> dict:
    """MC1d runtime safety sweep: is any row of a LOCKED collection without a company (a write behind the guard's back,
    an older build serving the database)? One index-backed existence probe per locked collection. A hit flips that
    collection to observe at once (the rows are visible again), turns System Health red, writes a history row, then
    the idempotent stamping step re-runs (verified backup first) and the lock returns only at 0 missing."""
    t0 = time.perf_counter()
    q_n = 0
    with cs.platform("MC1d lock sweep"):
        wm = ((await db.platform_settings.find_one({"key": "mc1_stamp"}, {"_id": 0, "value": 1})) or {}).get("value")
        cut = ((await db.platform_settings.find_one({"key": "mc1_stamping"}, {"_id": 0, "cutover": 1})) or {}).get(
            "cutover"
        )
        q_n += 2
        if not (wm and wm.get("state") == "done" and cut):
            return {"skipped": "stamping has not finished"}
        found = {}
        for coll in sorted(cs.MODES):
            q = {"company_id": None, **ONLY.get(coll, {})}
            if coll in cs.AUDIT:
                q["created_at"] = {"$gte": cut}
            q_n += 1
            if await _db_raw[coll].find_one(q, {"_id": 1}):
                found[coll] = await _db_raw[coll].count_documents(q)
                q_n += 1
    out = {"at": datetime.now(UTC).isoformat(), "checked": len(cs.MODES), "queries": q_n, "found": found,
           "ms": round((time.perf_counter() - t0) * 1000, 1)}  # fmt: skip
    SWEEP.update(out, runs=SWEEP["runs"] + 1, state="re-stamping" if found else "ok")
    if found:
        await _reopen(found)
        await _persist_sweep()  # System Health red at once (collection + count)
        home = await company_home.home_company_id()
        from utils import write_audit

        with cs.use_company(home, "job:mc1_sweep"):
            await write_audit(None, "mc1.lock.reopened", "company_lock", "*", after=found, company_id=home)
        with cs.platform("MC1d lock sweep"):
            await db.platform_settings.update_one(
                {"key": "mc1_sweep_history"},
                {"$push": {"value": {"$each": [{"at": out["at"], "found": found}], "$slice": -50}}},
                upsert=True,
            )
        res = await run()
        SWEEP.update(state="ok" if res.get("state") == "done" else res.get("state"), restamp=res.get("state"))
        out["restamp"] = {k: res.get(k) for k in ("state", "stamped", "enforced_now", "failed")}
    await _persist_sweep()
    return out


async def _persist_sweep():
    with cs.platform("MC1d lock sweep"):  # every process's System Health shows the last sweep
        await db.platform_settings.update_one({"key": "mc1_sweep"}, {"$set": {"value": dict(SWEEP)}}, upsert=True)


async def sweep_loop():
    """Every SWEEP_S, on one process at a time (lease mc1_sweep)."""
    from services.leader import try_acquire

    while SWEEP_S > 0:
        await asyncio.sleep(SWEEP_S)
        try:
            if (await try_acquire("mc1_sweep"))[0]:
                await sweep_once()
        except Exception:  # noqa: BLE001 — the next sweep tries again
            log.exception("MC1d lock sweep failed")


async def status() -> dict:
    """System Health: stamping state + the collections that failed verification (red)."""
    with cs.platform("System Health"):
        wm = ((await db.platform_settings.find_one({"key": "mc1_stamp"}, {"_id": 0, "value": 1})) or {}).get("value")
        bad = await db.scope_modes.find({"verified": False}, {"_id": 0, "collection": 1, "missing": 1}).to_list(None)
        sw = ((await db.platform_settings.find_one({"key": "mc1_sweep"}, {"_id": 0, "value": 1})) or {}).get(
            "value"
        ) or {}
    return {"stamp": {k: (wm or {}).get(k) for k in ("state", "at", "cutover", "stamped", "took_s", "failed")},
            "running": STATE.get("state") in ("backup", "stamping"), "failed": bad, "enforced": sorted(cs.MODES),
            "sweep": {k: sw.get(k) for k in ("at", "state", "found", "checked", "queries", "ms", "restamp")},
            "red": bool(bad) or (wm or {}).get("state") == "backup failed" or sw.get("state") not in (None, "ok")}  # fmt: skip
