"""3V-C REQ-725…726 / REQ-743: a file link goes only to a user who may view the record the file belongs to, with that
record's screen rule (its view permission + project scope). KYC keeps its stricter reveal gate on top.
Switch: KKT_FILE_ACCESS_RULE=0 falls back to the old company-only rule (rollback without a deploy of code)."""

import logging
import os

from db import db
from deps import has_full_scope
from permissions import canonical
from utils import ApiError

log = logging.getLogger(__name__)
DENIED = "You don't have access to this file"

# parent kind → (any of these view permissions, collection that carries the parent's project_id or None)
RULES = {
    "booking": (("sales.booking.view", "sales.agreement.view"), "bookings"),
    "co_applicant": (("sales.customer.view",), None),
    "customer": (("sales.customer.view",), None),
    "company": ((), None),
    "milestone": (("construction.photo.view", "construction.update.view", "construction.stage.view"), None),
    "ticket": (("service.ticket.view",), "service_requests"),
}
_UNMAPPED: set = set()


async def _project_of(f: dict, coll: str | None) -> str | None:
    if f.get("project_id") or not coll or not f.get("entity_id"):
        return f.get("project_id")
    p = await db[coll].find_one({"id": f["entity_id"], "company_id": f.get("company_id")}, {"_id": 0, "project_id": 1})
    return (p or {}).get("project_id")


async def can_view(user: dict, f: dict) -> bool:
    if f.get("company_id") != user.get("company_id"):
        return False
    if os.environ.get("KKT_FILE_ACCESS_RULE", "1") == "0" or user.get("role_name") == "Super Admin":
        return True
    rule = RULES.get(f.get("entity_type") or "")
    if rule is None:  # unknown / legacy parent: today's company rule, logged once (REQ-743 — never block by surprise)
        if f.get("entity_type") not in _UNMAPPED:
            _UNMAPPED.add(f.get("entity_type"))
            log.warning("file_access: unmapped parent kind %r falls back to the company rule", f.get("entity_type"))
        return True
    perms, coll = rule
    have = user.get("permissions") or set()
    if perms and not any(canonical(p) in have for p in perms):
        return False
    pid = await _project_of(f, coll)
    return not pid or has_full_scope(user) or pid in (user.get("project_scope") or [])


async def ensure_view(user: dict, f: dict) -> None:
    if not await can_view(user, f):
        raise ApiError(403, DENIED, "FILE_FORBIDDEN")
