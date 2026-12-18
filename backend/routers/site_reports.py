"""Phase CX: Site Reports (SitePe). Home company (KKT) only: every route answers 404 for any other company (REQ-1119)."""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from core.errors import ApiError
from db import db
from deps import get_current_user
from services import site_reports as sr
from utils import StrictModel, client_ip, get_or_404, write_audit

router = APIRouter(prefix="/site-reports", tags=["site-reports"])
NO_STORE = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}


async def _home(user: dict) -> dict:
    from services.company_home import home_company_id

    if not user.get("company_id") or user["company_id"] != await home_company_id():
        raise ApiError(404, "Not found", "NOT_FOUND")
    return user


async def home_user(user: dict = Depends(get_current_user)) -> dict:
    return await _home(user)


async def home_role_viewer(user: dict = Depends(get_current_user)) -> dict:
    await _home(user)  # the role screen's own code, checked here so the permission registry is not changed
    if not (user.get("is_super_admin") or "admin.role.view" in (user.get("permissions") or ())):
        raise ApiError(403, "You do not have permission to view roles", "FORBIDDEN")
    return user


async def home_boss(user: dict = Depends(get_current_user)) -> dict:
    await _home(user)
    if not sr.is_boss(user):
        raise ApiError(403, "Only the Owner or a Super Admin can do this", "OWNER_OR_SUPER_ADMIN_ONLY")
    return user


@router.get("/me")
async def me(user: dict = Depends(home_user)):
    a = await sr.access_of(user)
    return {
        "allowed": a["mode"] != "none",
        "mode": a["mode"],
        "reports": len(a["reports"] or []),
        "manage": sr.is_boss(user),
    }


async def _press_row(user: dict, request: Request, a: dict, result, kind: str | None):
    sent = "All reports" if a["mode"] == "all" else len(a["reports"] or [])
    title = "Site Reports opened" if kind is None else f"Site Reports refused ({sr.REASONS[kind]})"
    await write_audit(
        user,
        "site_reports.open" if kind is None else "site_reports.refused",
        "site_reports",
        "sitepe",
        after={"title": title, "person": user.get("name"), "role": sr.role_label(user), "reports_sent": sent, "result": result},
        ip=client_ip(request),
    )  # fmt: skip


@router.post("/open")
async def open_site_reports(request: Request, user: dict = Depends(home_user)):
    """REQ-1090…1113: a fresh one-time SitePe link on every press. The link is never stored or logged."""
    a = await sr.access_of(user)
    if a["mode"] == "none":
        await _press_row(user, request, a, 403, "no_access")
        raise ApiError(403, "You do not have access to Site Reports", "SITE_REPORTS_NO_ACCESS")
    try:
        url = await sr.open_link(user.get("name") or "", sr.role_label(user), a["reports"])
    except sr.Refused as e:
        await _press_row(user, request, a, e.result, e.kind)
        if e.kind == "busy":
            body = {
                "detail": sr.COPY["busy"],
                "code": sr.CODES["busy"],
                "error": {"code": sr.CODES["busy"], "message": sr.COPY["busy"]},
            }
            return JSONResponse(body, status_code=429, headers={"Retry-After": "60", **NO_STORE})
        raise ApiError(424, sr.COPY[e.kind], sr.CODES[e.kind]) from None
    await _press_row(user, request, a, 200, None)
    return JSONResponse({"site_reports_url": url, "expires_in": 300}, headers=NO_STORE)


# ── Settings → Site Reports (SitePe) ──


@router.get("/settings")
async def settings_overview(user: dict = Depends(home_boss)):
    return await sr.overview()


@router.post("/settings/check")
async def settings_check(request: Request, user: dict = Depends(home_boss)):
    before = (await sr.stored()).get("status")
    await sr.check()
    out = await sr.overview()
    await write_audit(user, "site_reports.check", "site_reports", "sitepe", before={"status": before},
                      after={"title": "SitePe connection checked", "status": out["label"], "reports_on": out["reports_on"]},
                      ip=client_ip(request))  # fmt: skip
    return out


# ── role-wise access (the role access screen's "Site Reports (SitePe)" section) ──


@router.get("/catalog")
async def catalog(user: dict = Depends(home_role_viewer)):
    rows, source = await sr.catalog()
    return {"source": source, "reports": rows}


async def _role_view(role: dict, user: dict) -> dict:
    rows, source = await sr.catalog()
    live = {r["id"] for r in rows}
    locked = role.get("name") == "Super Admin"
    s = {"mode": "all", "reports": []} if locked else sr.setting_of(role)
    return {
        **s,
        "removed": [i for i in s["reports"] if i not in live],
        "locked": locked,
        "source": source,
        "can_edit": sr.is_boss(user) and not locked,
    }


@router.get("/roles/{role_id}")
async def role_setting(role_id: str, user: dict = Depends(home_role_viewer)):
    return await _role_view(await get_or_404(db.roles, role_id, "Role", {"company_id": user["company_id"]}), user)


class RoleSetting(StrictModel):
    mode: str
    reports: list[str] = []


@router.put("/roles/{role_id}")
async def role_setting_save(role_id: str, body: RoleSetting, request: Request, user: dict = Depends(home_boss)):
    """REQ-1103/1104: kept on the role itself (the RBAC baseline sync only touches permissions), history before → after."""
    role = await get_or_404(db.roles, role_id, "Role", {"company_id": user["company_id"]})
    if role.get("name") == "Super Admin":
        raise ApiError(409, "Super Admin always has every Site Report", "SYSTEM_ROLE")
    if body.mode not in sr.MODES:
        raise ApiError(422, "Choose No access, All reports or single reports", "VALIDATION_ERROR")
    before = sr.setting_of(role)
    ids = sorted(set(body.reports)) if body.mode == "some" else []
    rows, _src = await sr.catalog()
    unknown = sorted(
        set(ids) - {r["id"] for r in rows} - set(before["reports"])
    )  # a removed id already ticked may stay
    if unknown:
        raise ApiError(422, f"Not a SitePe report: {', '.join(unknown[:5])}", "VALIDATION_ERROR")
    after = {"mode": body.mode, "reports": ids}
    if after != before:
        await db.roles.update_one({"id": role_id, "company_id": user["company_id"]}, {"$set": {"site_reports": after}})
        await write_audit(user, "role.site_reports", "role", role_id, before={"name": role["name"], "site_reports": before},
                          after={"name": role["name"], "site_reports": after}, ip=client_ip(request))  # fmt: skip
    return await _role_view({**role, "site_reports": after}, user)
