"""In-app notifications fan-out (leaf service: no routers imports)."""

from datetime import UTC, datetime

from db import db
from utils import base_doc, now_iso

_ROLE_USERS: dict = {}


async def _role_users(company_id: str, roles: tuple) -> list[dict]:
    """3I: one stage complete notifies the same roles for every bill — the lookup is shared for 2 s."""
    import asyncio
    import time

    key = (company_id, roles)
    hit = _ROLE_USERS.get(key)
    if hit and time.monotonic() - hit[0] < 2:
        return await asyncio.shield(hit[1])  # 3I: single-flight — concurrent bills of one stage share the lookup
    if len(_ROLE_USERS) > 256:
        _ROLE_USERS.clear()
    t = asyncio.ensure_future(_load_role_users(company_id, roles))
    _ROLE_USERS[key] = (time.monotonic(), t)
    try:
        return await asyncio.shield(t)
    except Exception:
        _ROLE_USERS.pop(key, None)
        raise


async def _load_role_users(company_id: str, roles: tuple) -> list[dict]:
    role_ids = [
        r["id"]
        for r in await db.roles.find(
            {"company_id": company_id, "name": {"$in": list(roles)}}, {"_id": 0, "id": 1}
        ).to_list(None)
    ]
    users = await db.users.find(
        {
            "company_id": company_id,
            "$or": [{"role_id": {"$in": role_ids}}, {"role_ids": {"$in": role_ids}}],
            "is_active": True,
        },
        {"_id": 0, "id": 1},
    ).to_list(None)
    return users


async def notify_roles(
    company_id: str,
    roles: list[str],
    title: str,
    body: str,
    kind: str,
    entity_type: str,
    entity_id: str,
    link: str | None = None,
    exclude: set | None = None,
):
    users = [u for u in await _role_users(company_id, tuple(sorted(roles))) if u["id"] not in (exclude or set())]
    if not users:
        return
    now = now_iso()
    await db.notifications.insert_many(
        [
            {
                **base_doc(None, company_id),
                "ttl_dt": datetime.now(UTC),  # 5S S7: TTL 90 days (db.py)
                "user_id": u["id"],
                "title": title,
                "body": body,
                "kind": kind,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "link": link,
                "read": False,
                "created_at": now,
            }
            for u in users
        ]
    )


async def notify_users(
    company_id: str,
    user_ids: list[str],
    title: str,
    body: str,
    kind: str,
    entity_type: str,
    entity_id: str,
    link: str | None = None,
):
    ids = [u for u in dict.fromkeys(user_ids) if u]
    if not ids:
        return
    now = now_iso()
    await db.notifications.insert_many(
        [
            {
                **base_doc(None, company_id),
                "ttl_dt": datetime.now(UTC),  # 5S S7: TTL 90 days (db.py)
                "user_id": u,
                "title": title,
                "body": body,
                "kind": kind,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "link": link,
                "read": False,
                "created_at": now,
            }
            for u in ids
        ]
    )
