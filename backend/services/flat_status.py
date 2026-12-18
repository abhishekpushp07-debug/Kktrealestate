"""Phase A3-1 (REQ-839…843): the ONE flat status rule set behind every status path.

Manual statuses change any-to-any in one step; Booked/Sold are never touched; each flat update is atomic on
(status, version), so a racing booking or edit makes it skip ("changed by someone — refresh"), never lose an update.
"""

import asyncio
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from pymongo import ReturnDocument

from db import db
from services.counters import apply_status_delta
from utils import ApiError, now_iso, write_audit

MANUAL = ("Available", "Hold", "Blocked", "Not for sale")
LOCKED = ("Booked", "Sold")
RELEASE_ANY = "inventory.hold.release_any"
UNDO_SECONDS = 15
_EVENT = {"Hold": "flat.held", "Blocked": "flat.blocked", "Not for sale": "flat.status"}


def _event(old: str, new: str, extend: bool) -> str:
    if extend:
        return "flat.hold_extended"
    if new == "Available":
        return {"Hold": "flat.released", "Blocked": "flat.unblocked"}.get(old, "flat.status")
    return _EVENT[new]


def _perm_for(old: str, new: str) -> list[str]:
    need = []
    if new == "Hold":
        need.append("inventory.hold.create")
    if old == "Hold" and new != "Hold":
        need.append("inventory.hold.release")
    if new in ("Blocked", "Not for sale") or old in ("Blocked", "Not for sale"):
        need.append("inventory.block.set")
    return need


def expiry(v: str | None) -> str:
    if not v:
        raise ApiError(422, "Hold expiry is required (date and time, no default)", "HOLD_EXPIRY_REQUIRED")
    try:
        dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
    except ValueError:
        raise ApiError(422, "expires_at must be an ISO date-time", "VALIDATION_ERROR")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    if dt <= datetime.now(timezone.utc):
        raise ApiError(422, "Hold expiry must be in the future", "HOLD_EXPIRY_PAST")
    return dt.isoformat()


def _skip(f: dict, code: str, reason: str) -> dict:
    return {"flat_id": f["id"], "flat_number": f.get("flat_number"), "code": code, "reason": reason}


def _check(f: dict, target: str, user: dict, versions: dict | None, extend: bool, check_perms: bool):
    """The rule set for one flat: a skip dict, or None when the change may go ahead."""
    st = f.get("status")
    if st in LOCKED:
        return _skip(f, "LOCKED", f"is {st} — open the booking to cancel or transfer")
    if st not in MANUAL:
        return _skip(f, "NOT_MANUAL", f"is {st}")
    if versions and f["id"] in versions and versions[f["id"]] != f.get("version", 1):
        return _skip(f, "VERSION", "changed by someone — refresh")
    if st == target and not (target == "Hold" and extend):
        return _skip(f, "NO_CHANGE", f"already {st}")
    if extend and st != "Hold":
        return _skip(f, "NO_CHANGE", "not on hold")
    holder = (f.get("hold") or {}).get("for_user_id")
    if st == "Hold" and holder not in (user["id"], None) and RELEASE_ANY not in user["permissions"]:
        return _skip(f, "NOT_YOUR_HOLD", "held by another user")
    if check_perms:
        miss = [p for p in _perm_for(st, target) if p not in user["permissions"]]
        if miss:
            return _skip(f, "PERMISSION", f"needs {miss[0]}")
    return None


def _update(f: dict, target: str, user: dict, now: str, hold: dict | None, reason, note, extend: bool) -> dict:
    if extend:
        return {
            "hold.expires_at": hold["expires_at"],
            "hold.expiry_warned": False,
            "hold.extended_by": user["id"],
            "hold.extended_at": now,
        }
    upd = {
        "status": target,
        "status_changed_at": now,
        "status_changed_by": user["id"],
        "status_reason": reason or note or ("Released" if target == "Available" else None),
        "hold": None,
    }
    if target == "Hold":
        upd["hold"] = {"note": note, "created_by": user["id"], "created_at": now, **hold}
        upd["hold"].setdefault("for_user_id", user["id"])
        upd["hold"]["for_user_id"] = upd["hold"]["for_user_id"] or user["id"]
    if target in ("Blocked", "Not for sale"):
        upd["block"] = {"reason": reason, "note": note, "created_by": user["id"], "created_at": now}
    elif "block" in f or target == "Available":
        upd["block"] = None
    return upd


_KEEP = ("status", "hold", "block", "status_reason", "status_changed_at", "status_changed_by")


async def change(
    user: dict,
    flats: list[dict],
    target: str,
    *,
    hold: dict | None = None,
    reason: str | None = None,
    note: str | None = None,
    versions: dict | None = None,
    extend: bool = False,
    check_perms: bool = False,
    event: str | None = None,
    ip: str = "",
    undo: bool = True,
) -> dict:
    """Apply `target` to each flat doc. Returns {batch_id, changed, skipped, undo_token, undo_expires_at}."""
    if target not in MANUAL:
        raise ApiError(
            409, f"Status {target} is set by the booking engine and cannot be set manually", "STATUS_NOT_MANUAL"
        )
    batch, now = uuid.uuid4().hex[:12], now_iso()
    changed, skipped, undo_items = [], [], []

    async def one(f: dict):
        why = _check(f, target, user, versions, extend, check_perms)
        if why:
            return why, None
        upd = _update(f, target, user, now, hold, reason, note, extend)
        v = f.get("version", 1)
        q = {"id": f["id"], "status": f["status"], "version": v} if "version" in f else {
            "id": f["id"], "status": f["status"], "version": {"$exists": False}}  # fmt: skip
        after = await db.flats.find_one_and_update(
            q,
            {"$set": {**upd, "updated_at": now}, "$inc": {"version": 1}},
            {"_id": 0},
            return_document=ReturnDocument.AFTER,
        )
        if after is None:  # conditional on status + version: a racing booking or change wins, nothing is lost
            return _skip(f, "VERSION", "changed by someone — refresh"), None
        if not extend:
            await apply_status_delta(f["block_id"], f["project_id"], f["status"], target)
        await write_audit(
            user,
            event or _event(f["status"], target, extend),
            "flat",
            f["id"],
            before={k: f.get(k) for k in ("id", "flat_number", *_KEEP)},
            after={k: after.get(k) for k in ("id", "flat_number", "version", *_KEEP)}
            | {"reason": reason or note, "batch_id": batch},
            ip=ip,
        )
        return None, (f, after)

    for i in range(0, len(flats), 16):  # Q-148: flats are independent (per-flat conditional writes), 16 at a time
        for why, done in await asyncio.gather(*(one(f) for f in flats[i : i + 16])):
            if why:
                skipped.append(why)
                continue
            f, after = done
            changed.append({"flat_id": f["id"], "flat_number": f.get("flat_number"), "from": f["status"], "to": target})
            undo_items.append(
                {"flat_id": f["id"], "version": after.get("version"), "prev": {k: f.get(k) for k in _KEEP}}
            )
    out = {"batch_id": batch, "changed": changed, "skipped": skipped, "undo_token": None, "undo_expires_at": None}
    if undo and undo_items:
        exp = datetime.now(timezone.utc) + timedelta(seconds=UNDO_SECONDS)
        tok = secrets.token_urlsafe(16)
        await db.flat_status_undo.delete_many({"expires_at": {"$lt": now}})
        await db.flat_status_undo.insert_one(
            {"token": tok, "batch_id": batch, "user_id": user["id"], "expires_at": exp.isoformat(), "items": undo_items}
        )
        out |= {"undo_token": tok, "undo_expires_at": exp.isoformat()}
    return out


async def undo(user: dict, token: str, ip: str = "") -> dict:
    """REQ-841: restore status, hold and block for flats untouched since the batch (same version)."""
    doc = await db.flat_status_undo.find_one_and_delete({"token": token, "user_id": user["id"]}, {"_id": 0})
    if not doc or doc["expires_at"] < now_iso():
        raise ApiError(410, "Undo has expired", "UNDO_EXPIRED")
    restored, skipped, now = [], [], now_iso()
    for it in doc["items"]:
        cur = await db.flats.find_one({"id": it["flat_id"]}, {"_id": 0})
        r = await db.flats.update_one(
            {"id": it["flat_id"], "version": it["version"]},
            {"$set": {**it["prev"], "updated_at": now}, "$inc": {"version": 1}},
        )
        if not r.modified_count:
            skipped.append(_skip(cur or {"id": it["flat_id"]}, "VERSION", "changed since — not undone"))
            continue
        await apply_status_delta(cur["block_id"], cur["project_id"], cur["status"], it["prev"]["status"])
        await write_audit(
            user,
            "flat.status",
            "flat",
            it["flat_id"],
            before={k: cur.get(k) for k in ("id", "flat_number", *_KEEP)},
            after={
                "id": it["flat_id"],
                "flat_number": cur.get("flat_number"),
                **it["prev"],
                "undo_of": doc["batch_id"],
            },
            ip=ip,
        )
        restored.append(it["flat_id"])
    return {"batch_id": doc["batch_id"], "restored": restored, "skipped": skipped}
