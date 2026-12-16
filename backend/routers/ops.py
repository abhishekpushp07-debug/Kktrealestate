from services import clock

"""Phase D5: /api/admin/ops — in-process observability snapshot (Super Admin)."""
import os
import time

from fastapi import APIRouter, Depends, Request

from db import POOL, db
from dbtiming import POOL_STATS
from deps import require
from routers.files import storage_usage
from services import alerts, job_runs, loadshed, ttlcache
from utils import ApiError, client_ip, write_audit

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/ops/after-commit/drain")
async def after_commit_drain(user: dict = Depends(require("admin.system_health.view"))):
    """Waits (≤30 s) for queued after-commit work (audit snapshots, auto documents) — used before whole-company checks."""
    from services import after_commit

    return {"pending": await after_commit.drain(30)}


async def _client_ip_check(request: Request) -> dict:
    """B3-r2: which source gave this request's client IP, how many distinct IPs the last 50 sign-ins came from, and a
    red warning when the derived IP is a proxy (Cloudflare / Google LB) — i.e. the hop count is wrong on this host."""
    from core.client_ip import IP_STATS, TRUSTED_PROXY_HOPS, client_ip_info, is_proxy_ip

    ip, src = client_ip_info(request)
    rows = await db.login_events.find({}, {"_id": 0, "ip": 1}).sort("created_at", -1).limit(50).to_list(50)
    ips = {r["ip"] for r in rows if r.get("ip")}
    proxied = sorted(i for i in ips if is_proxy_ip(i))
    bad = is_proxy_ip(ip) or bool(proxied) or bool(IP_STATS["proxy_skipped"])
    return {"source": src, "hops": TRUSTED_PROXY_HOPS, "your_ip": ip, "distinct_last_50": len(ips),
            "sign_ins_seen": len(rows), "proxy_ips_seen": proxied, "stats": dict(IP_STATS),
            "warning": "Client IP looks like a proxy address — per-IP limits are off; set TRUSTED_PROXY_HOPS" if bad
            else None}  # fmt: skip


@router.get("/ops")
async def ops(request: Request, window: int = 900, user: dict = Depends(require("admin.system_health.view"))):
    from infra import START_TIME, ops_snapshot
    from server import STARTUP

    snap = ops_snapshot(max(60, min(window, 900)))
    rm = await db.settings.find_one({"key": "read_models_v1"}, {"_id": 0, "value": 1})
    oldest = (
        await db.project_summaries.find({}, {"_id": 0, "computed_at": 1}).sort("computed_at", 1).limit(1).to_list(1)
    )
    staleness_s = None
    if oldest:
        from datetime import datetime

        try:
            staleness_s = round((clock.now() - datetime.fromisoformat(oldest[0]["computed_at"])).total_seconds())
        except Exception:  # noqa: BLE001
            staleness_s = None
    try:
        import resource

        rss_mb = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except Exception:  # noqa: BLE001
        rss_mb = None
    srv = await db.command("serverStatus") if os.environ.get("OPS_SERVER_STATUS", "1") == "1" else {}
    return {
        "generated_at": time.time(),
        "uptime_s": round(time.time() - START_TIME),
        "startup": STARTUP,
        "process": {"pid": os.getpid(), "rss_mb": rss_mb, "db_name": os.environ.get("DB_NAME")},
        "requests": {
            k: snap[k]
            for k in ("window_s", "requests", "rps", "p50_ms", "p95_ms", "by_group", "slow", "errors_by_code")
        },
        "jobs": snap["jobs"],
        "load_shed": loadshed.snapshot(),
        "pool": {**POOL_STATS, "max_pool_size": POOL["maxPoolSize"]},
        "caches": {"ttlcache": ttlcache.snapshot(), "redis": await __import__("services.cache").cache.health()},
        "report_figures": await db.system_checks.find_one({"name": "report_figures"}, {"_id": 0}),  # 3I REQ-360
        "member_numbers": await db.system_checks.find_one({"name": "member_numbers"}, {"_id": 0}),  # 3I
        "pdf_fonts": __import__("services.fonts", fromlist=["x"]).status(),
        "db_size": await __import__("services.db_size", fromlist=["x"]).status(),  # 5S S7 REQ-688
        "first_launch": await __import__(
            "services.first_launch", fromlist=["x"]
        ).status(),  # red when a TTF did not ship
        "alerts": alerts.LAST,
        "client_ip": await _client_ip_check(request),  # B3-r2
        "backup": await _backup_status(),
        "company_lock": await __import__("services.company_stamp", fromlist=["x"]).status(),  # MC1b
        "storage": await storage_usage(),
        "file_storage": await file_storage_status(),
        "supabase_storage": await __import__("services.media", fromlist=["x"]).status(),
        "uniqueness": ((await db.settings.find_one({"key": "invariants_v1"}, {"_id": 0, "value.uniqueness": 1})) or {})
        .get("value", {})
        .get("uniqueness", []),
        "job_runs": await job_runs.health(),
        "review_3ir": await _review_3ir(),
        "read_models": {"last_full_refresh": (rm or {}).get("value"), "oldest_project_summary_age_s": staleness_s},
        "cache": ttlcache.HITS,
        "db_pool": {
            "config": POOL,
            "live": POOL_STATS,
            "server": {
                "connections": (srv.get("connections") or {}),
                "opcounters": (srv.get("opcounters") or {}),
                "version": srv.get("version"),
            }
            if srv
            else None,
        },
    }


async def _review_3ir() -> dict:
    """3IR System Health lines: transaction mode confirmed, holds without a future expiry, results too large for the
    shared cache, booking-lease renewals, 0-access indexes (kept, listed for a later decision), off-cluster backup."""
    from datetime import UTC, datetime, timedelta

    from services import booking_lock, cache
    from uow import STATE as UOW

    stale = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
    holds = await db.flats.find(
        {
            "status": "Hold",
            "$or": [{"hold.expires_at": {"$not": {"$type": "string"}}}, {"hold.expires_at": {"$lt": stale}}],
        },
        {"_id": 0, "flat_number": 1, "block_name": 1, "hold.expires_at": 1},
    ).to_list(50)
    zero = []
    for coll in ("payments", "bookings", "customers", "flats", "demands", "audit_logs", "leads"):
        try:
            async for s in db[coll].aggregate([{"$indexStats": {}}]):
                if s["name"] != "_id_" and not s["accesses"]["ops"]:
                    zero.append(
                        {"index": f"{coll}.{s['name']}", "accesses": 0, "since": str(s["accesses"]["since"])[:16]}
                    )
        except Exception:  # noqa: BLE001 — $indexStats may be refused on some tiers
            break
    off = await db.settings.find_one({"key": "last_offsite_backup"}, {"_id": 0, "value": 1})
    return {
        "transaction_mode": {"mode": UOW["mode"], "confirmed": UOW["confirmed"], "attempts": UOW["attempts"]},
        "holds_without_future_expiry": holds,
        "cache_too_large": cache.TOO_LARGE,
        "lease_renewals": booking_lock.RENEWALS,
        "zero_access_indexes": zero,
        "offsite_backup": (off or {}).get("value"),
    }


async def file_storage_status() -> dict:
    """3S REQ-465: File & media storage used of the 5 GB (ledger of every write + the one-time "before 3S" estimate),
    by purpose; amber ≥ 70 %, red ≥ 90 %; ≥ 95 % pauses optional writes (backups, re-generated copies)."""
    import storage
    from tools import backup as BK

    rows = await db.storage_ledger.aggregate(
        [
            {"$match": {"real": True, "provider": {"$ne": "supabase"}}},
            {"$group": {"_id": "$purpose", "bytes": {"$sum": "$bytes"}, "objects": {"$sum": 1}}},
        ]
    ).to_list(None)
    base = ((await db.settings.find_one({"key": "storage_before_3s"}, {"_id": 0, "value": 1})) or {}).get("value") or {}
    by = sorted(
        ({"purpose": r["_id"], "bytes": r["bytes"], "objects": r["objects"]} for r in rows), key=lambda r: -r["bytes"]
    )
    if base.get("bytes"):
        by.append({"purpose": "before 3S (estimate)", "bytes": int(base["bytes"]), "objects": base.get("objects")})
    used = sum(r["bytes"] for r in by)
    pct = round(used * 100 / storage.QUOTA_BYTES, 1)
    last = ((await db.settings.find_one({"key": "last_offsite_backup"}, {"_id": 0, "value": 1})) or {}).get("value")
    return {
        "used_bytes": used,
        "quota_bytes": storage.QUOTA_BYTES,
        "percent": pct,
        "tone": "red" if pct >= 90 else "amber" if pct >= 70 else "ok",
        "optional_writes_paused": pct >= 95,
        "by_purpose": by,
        "real_storage": storage.is_real(),
        "offsite": {
            "policy": BK.offsite_policy(),
            "last": {k: (last or {}).get(k) for k in ("copied_at", "bytes", "archive", "why")} if last else None,
            "next": BK.next_offsite(last) or "by hand (preview)",
        },
    }


@router.post("/ops/storage/test")
async def storage_test_now(request: Request, user: dict = Depends(require("admin.data.backup"))):
    """3V-B REQ-722…723: round-trip on every bucket (Owner / Super Admin). Probes are removed whatever happens."""
    from services import storage_test

    if user.get("role_name") not in ("Owner", "Super Admin"):
        raise ApiError(403, "Only the Owner or a Super Admin can test storage", "FORBIDDEN")
    out = await storage_test.run()
    await write_audit(
        user, "admin.storage.test", "storage", out["folder"], after={"ok": out["ok"]}, ip=client_ip(request)
    )
    return out


@router.get("/ops/storage/cross-env")
async def storage_cross_env(user: dict = Depends(require("admin.data.backup"))):
    """Root (3V-C follow-up): files pointing to the other environment's folder — the Owner's list."""
    from services import storage_test

    return await storage_test.cross_env()


@router.post("/ops/offsite-copy")
async def offsite_copy_now(user: dict = Depends(require("admin.data.backup"))):
    """3S REQ-468: copy the latest local backup off-cluster by hand (skipped if identical to the last copy)."""
    from tools import backup as BK

    m = ((await db.settings.find_one({"key": "last_backup"}, {"_id": 0, "value": 1})) or {}).get("value")
    if not m:
        raise ApiError(409, "No local backup yet — run a backup first", "NO_BACKUP")
    return await BK.offsite_if_due(db, m, "manual")


async def _backup_status() -> dict:
    """Phase K.12: last app-level backup + restore drill; stale when > 26 h. (Managed Atlas keeps its own snapshots — this is the app-level export.)"""
    from datetime import datetime, timezone

    lb = await db.settings.find_one({"key": "last_backup"}, {"_id": 0, "value": 1})
    rd = await db.settings.find_one({"key": "last_restore_drill"}, {"_id": 0, "value": 1})
    py = ((await db.settings.find_one({"key": "backup_status"}, {"_id": 0, "value": 1})) or {}).get("value")
    good = await db.backup_runs.find_one({"verified": True}, {"_id": 0, "finished_at": 1}, sort=[("at", -1)])
    v = (lb or {}).get("value")
    last_at = max(filter(None, [(v or {}).get("created_at"), (good or {}).get("finished_at")]), default=None)
    age_h = (
        round((datetime.now(timezone.utc) - datetime.fromisoformat(last_at)).total_seconds() / 3600, 1)
        if last_at
        else None
    )
    return {
        "last_backup": v,
        "age_h": age_h,
        "stale": age_h is None or age_h > 26,
        "last_restore_drill": (rd or {}).get("value"),
        "py": py,  # 3V-A: nightly Python backup, both copies
        "offsite": await _offsite_status(),  # B4: the last verified Supabase copy (Q-183) + days kept
        "note": "App-level mongodump export; managed Atlas snapshots are separate",
    }


async def _offsite_status() -> dict:
    from datetime import UTC, datetime

    import supa
    from services import backup_offsite

    q = {"secondary.verified": True, "secondary.pruned": {"$ne": True}}
    last = await db.backup_runs.find_one(
        q, {"_id": 0, "id": 1, "secondary": 1, "finished_at": 1, "size": 1}, sort=[("at", -1)]
    )
    sec = (last or {}).get("secondary") or {}
    if last and not sec.get("at"):  # 3V-A single-file copy: one part, the run's own size and time
        sec = sec | {"at": last.get("finished_at"), "size": last.get("size"), "n_parts": 1}
    at = sec.get("at")
    age = round((datetime.now(UTC) - datetime.fromisoformat(at)).total_seconds() / 3600, 1) if at else None
    days, (gb, src) = await backup_offsite.kept_days(), supa.plan_gb()
    used = await backup_offsite.used_bytes()
    return {"last": backup_offsite.public(sec) | {"id": last["id"]} if last else None, "age_h": age}  | {
        "stale": age is None or age > 26, "kept_days": days, "kept_short": days is not None and days < 7,
        "plan": f"plan {gb:g} GB ({src})", "storage_pct": round(used * 100 / supa.plan_bytes()),
    }  # fmt: skip


@router.post("/alerts/{alert_id}/ack")
async def ack_alert(
    alert_id: str, body: dict, request: Request, user: dict = Depends(require("admin.system_health.view"))
):
    """Super Admin clears a resolved alert; it stays cleared while the values the rule looked at are unchanged, and re-fires when they change."""
    if "Super Admin" not in (user.get("role_names") or user.get("roles") or []):
        raise ApiError(403, "Only Super Admin can acknowledge alerts", "PERMISSION_DENIED")
    from services import alerts

    try:
        ack = await alerts.acknowledge(alert_id, user, (body or {}).get("note"))
    except ValueError:
        raise ApiError(404, f"Unknown alert '{alert_id}'", "NOT_FOUND")
    await write_audit(
        user,
        "alert.acknowledge",
        "alert",
        alert_id,
        after={"note": ack["note"], "fingerprint": ack["fingerprint"]},
        ip=client_ip(request),
    )
    return {"ok": True, "alert_id": alert_id, "ack": ack}


def _platform_operator(user: dict) -> None:
    """MC1d: the lock's switches are platform-wide — only the home company's people see or flip them."""
    from core import company_scope as cs

    if user.get("company_id") != cs.HOME["id"]:
        raise ApiError(403, "Only the platform's own company manages the company lock", "FORBIDDEN")


@router.get("/scope")
async def scope_status(user: dict = Depends(require("admin.system_health.view"))):
    """MC1: the company guard — per-collection mode, stamping state and what observe mode recorded."""
    from services import company_home

    _platform_operator(user)

    return await company_home.summary()


@router.post("/scope/mode")
async def scope_mode(body: dict, request: Request, user: dict = Depends(require("admin.access_control.manage"))):
    """REQ-1017: flip one collection between observe and enforce — instant, no data change."""
    from core import company_scope as cs
    from services import company_home

    _platform_operator(user)
    coll, mode = body.get("collection"), body.get("mode")
    if coll not in cs.SCOPED or mode not in ("observe", "enforce"):
        raise ApiError(400, "Unknown collection or mode", "BAD_PARAM")
    if mode == "enforce" and not (await company_home.verified(coll) and await company_home.missing_now(coll) == 0):
        raise ApiError(409, "This collection is not verified yet — it stays in observe", "NOT_READY")
    before = cs.mode(coll)
    modes = await company_home.set_mode(coll, mode, user["id"])
    await write_audit(user, "admin.scope.mode", "scope", coll, before={"mode": before}, after={"mode": mode},
                      ip=client_ip(request))  # fmt: skip
    return {"collection": coll, "mode": cs.mode(coll), "enforced": sorted(modes)}
