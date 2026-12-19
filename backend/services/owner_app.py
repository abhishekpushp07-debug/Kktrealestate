"""Phase OA1 (REQ-1133…1153): the हिंदू owner app's phone link — ask, approve, poll once for the device key, unlink.
Home company (KKT) only. Only SHA-256 hashes of device keys and poll secrets are stored (REQ-1139); keys, poll secrets
and PINs are never written to the DB, logs, history or ops (REQ-1140)."""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from core import company_scope
from db import db
from services import loadshed
from utils import new_id, now_iso, write_audit

PERM = "ownerapp.phone.link"  # REQ-1148 `ownerapp.link` (the registry's module.feature.action form; alias kept)
HOME_ONLY = frozenset({PERM})


def hidden_codes(user: dict) -> frozenset[str]:
    """R8 D1: a non-home company never holds the owner-app codes (rbac), so its permission lists leave them out too."""
    return frozenset() if user.get("company_id") == company_scope.HOME["id"] else HOME_ONLY


PENDING_HOURS, MAX_PENDING, MAX_LINKED = 24, 3, 3
LIVE = ("approved", "linked")  # approved = key not collected yet; linked = key delivered
ENDED = {"rejected": "rejected", "expired": "expired", "revoked": "revoked", "unlinked": "unlinked",
         "replaced": "replaced on this device", "deactivated": "person deactivated",
         "no_permission": "role lost Owner app access", "suspended": "company suspended"}  # fmt: skip
TITLES = {"ownerapp.link_asked": "Owner app link asked", "ownerapp.link_refused": "Owner app link refused",
          "ownerapp.approved": "Owner app phone approved", "ownerapp.rejected": "Owner app link rejected",
          "ownerapp.expired": "Owner app link expired", "ownerapp.revoked": "Owner app phone revoked",
          "ownerapp.unlinked": "Owner app phone unlinked", "ownerapp.panic": "Owner app panic: company locked", "ownerapp.key_refused": "Owner app key refused",
          "ownerapp.renamed": "Owner app phone renamed", "ownerapp.replaced": "Owner app phone replaced"}  # fmt: skip


def sha(v: str) -> str:
    return hashlib.sha256(v.encode()).hexdigest()


def new_secret() -> str:
    return secrets.token_urlsafe(32)  # 256 random bits


def tail(device_id: str | None) -> str:
    return (device_id or "")[-4:]


def expired(link: dict, now: datetime | None = None) -> bool:
    asked = datetime.fromisoformat(link["asked_at"])
    return link["status"] == "pending" and asked < (now or datetime.now(UTC)) - timedelta(hours=PENDING_HOURS)


def _who(actor: dict | None, link: dict) -> dict:
    return actor or {"id": link["user_id"], "name": link["person"], "company_id": link["company_id"]}


def _after(action: str, link: dict, extra: dict) -> dict:
    """REQ-1150: person, device name and the device id's last 4 — never the key, poll secret or PIN."""
    how = {"identified_by": link["identified_by"], "identifier": link.get("identifier")} if link.get("identified_by") else {}  # fmt: skip
    return {"title": TITLES[action], "person": link["person"], "device": link["device_name"],
            "device_id_last4": tail(link["device_id"]), **how, **extra}  # fmt: skip


async def history(actor: dict | None, action: str, link: dict, ip: str = "", **extra):
    await write_audit(_who(actor, link), action, "owner_app_link", link["id"], after=_after(action, link, extra), ip=ip,
                      company_id=link["company_id"])  # fmt: skip


async def end(link: dict, status: str, actor: dict | None, action: str, ip: str = "", **extra) -> bool:
    """Ends a link once (a later call finds it already ended and writes nothing)."""
    r = await db.owner_app_links.update_one(
        {"id": link["id"], "status": link["status"]},
        {"$set": {"status": status, "ended_at": now_iso(), "ended_reason": ENDED.get(status, status)}},
    )
    for h in (link.get("key_hash"), link.get("poll_hash")):
        loadshed.forget(h)  # r5 (REQ-1293): an ended link's key / poll secret is known-good no more, at once
    if r.modified_count:
        await write_audit(_who(actor, link), action, "owner_app_link", link["id"], after=_after(action, link, extra), ip=ip,
                          company_id=link["company_id"])  # fmt: skip
    return bool(r.modified_count)


async def expire_old(company_id: str, user_id: str | None = None):
    q = {"company_id": company_id, "status": "pending"}
    if user_id:
        q["user_id"] = user_id
    async for link in db.owner_app_links.find(q, {"_id": 0}):
        if expired(link):
            await end(link, "expired", None, "ownerapp.expired")


def row(link: dict) -> dict:
    keep = ("id", "person", "role", "device_name", "asked_at", "approved_at", "linked_at", "last_seen_at", "status",
            "identified_by", "identifier")  # fmt: skip
    return {k: link.get(k) for k in keep} | {"device_id_last4": tail(link.get("device_id"))}


def new_link(c: dict, user: dict, role: str, device_id: str, device_name: str, poll: str, ip: str) -> dict:
    return {"id": new_id(), "company_id": c["id"], "user_id": user["id"], "person": user.get("name") or "",
            "role": role, "device_id": device_id, "device_name": device_name, "status": "pending",
            "poll_hash": sha(poll), "key_hash": None, "asked_at": now_iso(), "ip": ip}  # fmt: skip
