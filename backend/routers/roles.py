from fastapi import APIRouter, Depends, Request
from pydantic import field_validator

from db import db
from deps import get_current_user, require, require_any
from permissions import PERMISSION_GROUPS, PERMISSION_SET
from services import owner_app
from utils import (
    ApiError,
    ListParams,
    StrictModel,
    apply_update,
    base_doc,
    client_ip,
    expected_version,
    get_or_404,
    now_iso,
    paginate,
    search_filter,
    write_audit,
)

router = APIRouter(tags=["roles"])


def _check_perms(v: list[str]):
    bad = [p for p in v if p not in PERMISSION_SET]
    if bad:
        raise ValueError(f"Unknown permission codes: {', '.join(bad)}")
    return sorted(set(v))


class RoleCreate(StrictModel):
    name: str
    description: str | None = None
    permissions: list[str]

    @field_validator("permissions")
    @classmethod
    def _p(cls, v):
        return _check_perms(v)


class RoleUpdate(StrictModel):
    name: str | None = None
    description: str | None = None
    permissions: list[str] | None = None
    is_active: bool | None = None
    version: int | None = None

    @field_validator("permissions")
    @classmethod
    def _p(cls, v):
        return _check_perms(v) if v is not None else v


@router.get("/permissions")
async def list_permissions(user: dict = Depends(get_current_user)):
    hide = owner_app.hidden_codes(user)
    groups = [(g, [{"code": c, "label": l} for c, l in perms if c not in hide]) for g, perms in PERMISSION_GROUPS]
    return {"groups": [{"group": g, "permissions": p} for g, p in groups if p]}


@router.get("/roles")
async def list_roles(
    params: ListParams = Depends(), user: dict = Depends(require_any("admin.role.view", "admin.user.view"))
):
    q = {"company_id": user["company_id"], **search_filter(params.search, ["name", "description"])}
    if not params.include_inactive:
        q["is_active"] = True
    res = await paginate(db.roles, q, params, params.sort_spec(["name", "created_at"]))
    ids = [r["id"] for r in res["items"]]
    counts = {
        c["_id"]: c["n"]
        for c in await db.users.aggregate(
            [
                {"$match": {"role_id": {"$in": ids}, "is_active": True}},
                {"$group": {"_id": "$role_id", "n": {"$sum": 1}}},
            ]
        ).to_list(None)
    }
    for r in res["items"]:
        r["user_count"] = counts.get(r["id"], 0)
    return res


@router.post("/roles", status_code=201)
async def create_role(body: RoleCreate, request: Request, user: dict = Depends(require("admin.role.create"))):
    if await db.roles.find_one({"company_id": user["company_id"], "name": body.name}):
        raise ApiError(409, "A role with this name already exists", "DUPLICATE_NAME")
    doc = {**base_doc(user, user["company_id"]), **body.model_dump(), "is_system": False}
    await db.roles.insert_one(doc)
    doc.pop("_id", None)
    await write_audit(user, "role.create", "role", doc["id"], after=doc, ip=client_ip(request))
    return doc


@router.get("/roles/{role_id}")
async def get_role(role_id: str, user: dict = Depends(require("admin.role.view"))):
    return await get_or_404(db.roles, role_id, "Role", {"company_id": user["company_id"]})


@router.patch("/roles/{role_id}")
async def update_role(
    role_id: str, body: RoleUpdate, request: Request, user: dict = Depends(require("admin.role.edit"))
):
    before = await get_or_404(db.roles, role_id, "Role", {"company_id": user["company_id"]})
    changes = body.model_dump(exclude_unset=True)
    changes.pop("version", None)
    if not changes:
        raise ApiError(400, "No changes supplied", "NO_CHANGES")
    if before.get("is_system"):
        if "name" in changes or changes.get("is_active") is False:
            raise ApiError(409, "System roles cannot be renamed or deactivated", "SYSTEM_ROLE")
        if before["name"] == "Super Admin" and "permissions" in changes:
            raise ApiError(409, "Super Admin permissions cannot be changed", "SYSTEM_ROLE")
    if "name" in changes and await db.roles.find_one(
        {"company_id": user["company_id"], "name": changes["name"], "id": {"$ne": role_id}}
    ):
        raise ApiError(409, "A role with this name already exists", "DUPLICATE_NAME")
    if changes.get("is_active") is False:
        n = await db.users.count_documents({"role_id": role_id, "is_active": True})
        if n:
            raise ApiError(409, f"Role is assigned to {n} active user(s); reassign them first", "IN_USE")
    after = await apply_update(db.roles, before, changes, expected_version(request, body.version), "Role")
    await write_audit(user, "role.update", "role", role_id, before=before, after=after, ip=client_ip(request))
    return after


class SectionSave(StrictModel):
    permissions: list[str]
    version: int


ROLES_ACCESS = {"admin.role.view", "admin.role.edit", "admin.access_control.manage"}


@router.get("/access/sections")
async def section_tree(user: dict = Depends(require("admin.role.view"))):
    """B1 REQ-896/903: the one mapping (sections → subsections → reports) + Special powers + advanced-only codes."""
    from routers import access_sections

    return access_sections.payload()


@router.post("/roles/{role_id}/sections/summary")
async def section_summary(role_id: str, body: SectionSave, user: dict = Depends(require("admin.role.view"))):
    """B1 REQ-899: "You are adding … / removing …" in section words, before saving."""
    from routers import access_sections

    role = await get_or_404(db.roles, role_id, "Role", {"company_id": user["company_id"]})
    old, new = set(role.get("permissions") or []), set(body.permissions)
    return access_sections.words(new - old, old - new) | {"changed": old != new}


@router.put("/roles/{role_id}/sections")
async def section_save(
    role_id: str, body: SectionSave, request: Request, user: dict = Depends(require("admin.role.edit"))
):
    """B1 REQ-899/900/902/906: same set → nothing written (byte-identical); stale version → refused; locks kept."""
    from routers import access_sections

    before = await get_or_404(db.roles, role_id, "Role", {"company_id": user["company_id"]})
    if int(before.get("version") or 0) != body.version:
        raise ApiError(409, "Changed by someone — reload", "VERSION_CONFLICT", {"current": before.get("version")})
    old, new = set(before.get("permissions") or []), set(body.permissions)
    if old == new:
        return {"changed": False, "role": before}
    bad = sorted(new - old - PERMISSION_SET)  # codes already held (even legacy ones) are kept as they are
    if bad:
        raise ApiError(422, f"Unknown permission codes: {', '.join(bad)}", "VALIDATION_ERROR")
    if before.get("name") == "Super Admin":
        raise ApiError(409, "Super Admin permissions cannot be changed", "SYSTEM_ROLE")
    from services.rbac import user_role_ids

    if role_id in (user.get("role_ids") or user_role_ids(user)) and (old - new) & ROLES_ACCESS:
        raise ApiError(409, "You cannot remove your own access to Roles", "SELF_ACCESS_CHANGE")
    try:
        after = await apply_update(
            db.roles, before, {"permissions": sorted(new)}, body.version if "version" in before else None, "Role"
        )
    except ApiError as e:
        if e.code != "VERSION_CONFLICT":
            raise
        raise ApiError(409, "Changed by someone — reload", "VERSION_CONFLICT") from None
    summary = access_sections.words(new - old, old - new)
    await write_audit(
        user,
        "role.section_access",
        "role",
        role_id,
        before={"permissions": before.get("permissions")},
        after={"permissions": after["permissions"], **summary},
        ip=client_ip(request),
    )
    return {"changed": True, "role": after, **summary}


@router.delete("/roles/{role_id}")
async def delete_role(role_id: str, request: Request, user: dict = Depends(require("admin.role.delete"))):
    before = await get_or_404(db.roles, role_id, "Role", {"company_id": user["company_id"]})
    if before.get("is_system"):
        raise ApiError(409, "System roles cannot be deleted", "SYSTEM_ROLE")
    n = await db.users.count_documents({"role_id": role_id, "is_active": True})
    if n:
        raise ApiError(409, f"Role is assigned to {n} active user(s); reassign them first", "IN_USE")
    await db.roles.update_one({"id": role_id}, {"$set": {"is_active": False, "updated_at": now_iso()}})
    after = await db.roles.find_one({"id": role_id}, {"_id": 0})
    await write_audit(user, "role.deactivate", "role", role_id, before=before, after=after, ip=client_ip(request))
    return after
