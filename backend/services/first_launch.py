"""First-launch reset: the first publish copies the preview database into production. A production host (ERP_PUBLIC_URL
not a preview host) holding the demo marker is that copy → lockdown (owner-only logins, no schedulers, red System Health)
until the owner runs the reset, which rebuilds DB_NAME as a clean production start and removes the marker for good."""

import logging
import os

from db import db

log = logging.getLogger("kkt.first_launch")
PHRASE = "RESET TO CLEAN START"
MESSAGE = "This database is a copy of the preview — run First-launch reset"
REFUSED = "Setup in progress — the owner must finish the first-launch reset"
STATE = {"locked": False}
_SYSTEM_DBS = {"admin", "local", "config"}


def owner_email() -> str:
    return (os.environ.get("OWNER_BOOTSTRAP_EMAIL") or "").strip().lower()


async def copied_preview() -> bool:
    import supa

    if supa.env_name() != "prod":
        return False
    return bool(await db.demo_marker.find_one({"demo": True}, {"_id": 1}))


async def refresh() -> bool:
    try:
        STATE["locked"] = await copied_preview()
    except Exception:  # noqa: BLE001 — DB not reachable yet: keep the last known state
        log.debug("first-launch check failed", exc_info=True)
    return STATE["locked"]


def login_refused(email: str) -> bool:
    return STATE["locked"] and (email or "").lower() != owner_email()


async def watch():
    """While locked, re-check every 30 s (another replica may have finished the reset)."""
    import asyncio

    while STATE["locked"]:
        await asyncio.sleep(30)
        await refresh()


async def extra_databases() -> list[dict]:
    try:
        r = await db.client.admin.command({"listDatabases": 1})
    except Exception:  # noqa: BLE001 — a restricted production user may not list databases
        return []
    return [
        {"name": d["name"], "size_mb": round(d.get("sizeOnDisk", 0) / 1048576, 1)}
        for d in r.get("databases", [])
        if d["name"] not in _SYSTEM_DBS and d["name"] != db.name
    ]


async def status() -> dict:
    copied = await refresh()
    return {
        "copied": copied,
        "tone": "red" if copied else "ok",
        "message": MESSAGE if copied else "Clean start — not a preview copy",
        "extra_databases": await extra_databases(),
    }


async def reset(user: dict, phrase: str) -> dict:
    """Allowed ONLY while copied_preview() holds. Crash-safe: the marker is removed last, so an interrupted run stays
    locked and can be run again (a restart re-seeds the owner first)."""
    from utils import ApiError

    if (phrase or "").strip() != PHRASE:
        raise ApiError(400, f'Type the phrase exactly: "{PHRASE}"', "PHRASE_MISMATCH")
    if not await copied_preview():
        raise ApiError(409, "Not a copied preview database — the first-launch reset is not available", "NOT_ALLOWED")
    dropped = {}
    for name in await db.list_collection_names():
        if name.startswith("system.") or name == "demo_marker":
            continue
        dropped[name] = await db[name].estimated_document_count()
        await db.drop_collection(name)
    log.warning("[first-launch] dropped %s collections in %s; rebuilding the clean start", len(dropped), db.name)
    from db import ensure_indexes

    await ensure_indexes()
    import server

    server.STARTUP.update(done=False)
    await server.startup_tasks()  # clean production seed: company shell, roles, owner, reference lists, defaults
    from utils import write_audit

    co = await __import__("services.company_home", fromlist=["x"]).home_company({"_id": 0, "id": 1})
    await write_audit(
        None,
        "system.first_launch_reset",
        "system",
        "first_launch",
        before={"collections": len(dropped), "documents": sum(dropped.values())},
        after={"by_email": user.get("email"), "db": db.name},
        company_id=(co or {}).get("id"),
    )
    await db.drop_collection("demo_marker")  # last: from here the action and the banner are gone for good
    await refresh()
    return {"ok": True, "collections_dropped": len(dropped), "documents_dropped": sum(dropped.values())}
