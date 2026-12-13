import asyncio

from services import clock

"""Bootstrap (one call to open the ERP), read-model endpoints, admin recompute."""
from fastapi import APIRouter, Depends, Request, Response

from core.company_scope import company_match as cm
from db import db
from deps import get_current_user, project_scope_filter, require
from infra import surfaces_enabled
from routers.catalogues import current_version, etag_response
from services.money import present_money
from services.read_models import get_dashboard, recompute_all
from utils import now_iso, strip_private

router = APIRouter(tags=["bootstrap"])


@router.get("/bootstrap")
async def bootstrap(request: Request, user: dict = Depends(get_current_user)):
    from services import ttlcache

    payload = await ttlcache.cached(f"boot:{user['id']}", 5, lambda: _bootstrap(request, user))
    r = etag_response(request, payload, max_age=30)
    r.headers["X-Server-Time"] = now_iso()
    return r


async def _bootstrap(request: Request, user: dict):
    cid = user["company_id"]
    pf = project_scope_filter(user)
    company = await db.companies.find_one(
        {"id": cid},
        {
            "_id": 0,
            "id": 1,
            "name": 1,
            "legal_name": 1,
            "tagline": 1,
            "short_code": 1,
            "gstin": 1,
            "rera_number": 1,
            "logo_url": 1,
            "address": 1,
            "financial_year_start_month": 1,
            "demand_due_days": 1,
            "receipt_prefix": 1,
        },
    )
    role = await db.roles.find_one({"id": user["role_id"]}, {"_id": 0, "id": 1, "name": 1, "description": 1})
    site = (
        await db.site_settings.find_one(
            {"company_id": cid}, {"_id": 0, "brand_name": 1, "portal_url": 1, "phone": 1, "whatsapp": 1, "email": 1}
        )
        or {}
    )
    sla = await db.settings.find_one({"key": "sla_hours"}, {"_id": 0, "value": 1})
    today = clock.today_iso()
    cnt = await asyncio.gather(
        db.notifications.count_documents({"user_id": user["id"], "read": False, "withdrawn": {"$ne": True}}),
        db.leads.count_documents(
            {
                "company_id": cid,
                **pf,
                "source": {"$in": ["Website", "Brochure", "Site Visit"]},
                "is_read": {"$ne": True},
            }
        ),
        db.payments.count_documents({"company_id": cid, **pf, "status": "Pending"}),
        db.site_visits.count_documents(
            {"company_id": cid, **pf, "date": today, "status": {"$in": ["Confirmed", "Rescheduled"]}}
        ),
        db.leads.count_documents(
            {
                "company_id": cid,
                **pf,
                "next_follow_up_at": {"$lte": clock.day_end_utc()},
                "status": {"$nin": ["Lost", "Converted"]},
            }
        ),
    )
    counts = dict(
        zip(("unread_notifications", "new_enquiries", "cheques_pending", "visits_today", "followups_due"), cnt)
    )
    me = strip_private(user)
    me["permissions"] = sorted(user["permissions"])
    payload = {
        "me": {k: me[k] for k in me if k not in ("permissions",)},
        "permissions": me["permissions"],
        "role": role,
        "project_scope": user.get("project_scope") or [],
        "company": company,
        "surfaces": {"public_website": surfaces_enabled(request), "customer_portal": surfaces_enabled(request)},
        "settings_public": {
            "portal_url": site.get("portal_url"),
            "brand_name": site.get("brand_name"),
            "sla_hours": (sla or {}).get("value"),
            "demand_due_days": (company or {}).get("demand_due_days", 15),
        },
        "catalogues_version": await current_version(),
        "counts": counts,
    }
    return payload


@router.get("/dashboard/snapshot")
async def dashboard_snapshot(
    request: Request, response: Response, user: dict = Depends(require("masters.project.view"))
):
    snap = await get_dashboard(user["company_id"], user.get("project_scope"))
    from datetime import UTC, datetime

    age = int((datetime.now(UTC) - datetime.fromisoformat(snap["computed_at"])).total_seconds())
    r = etag_response(
        request, present_money({"computed_at": snap["computed_at"], "age_s": age, **snap["payload"]}), max_age=15
    )
    r.headers["X-Data-Age"] = str(age)
    return r


@router.get("/projects/{project_id}/summary")
async def project_summary(project_id: str, response: Response, user: dict = Depends(require("masters.project.view"))):
    from deps import ensure_project_access
    from services.read_models import refresh_project

    ensure_project_access(user, project_id)
    from services.read_model_state import shared_pending
    from utils import get_or_404

    await get_or_404(db.projects, project_id, "Project", cm("projects", user["company_id"]))  # WPF
    s = (
        None
        if await shared_pending(f"p:{project_id}")
        else await db.project_summaries.find_one({"project_id": project_id}, {"_id": 0})
    )
    s = s or await refresh_project(project_id)
    if not s:
        from utils import ApiError

        raise ApiError(404, "Project not found", "NOT_FOUND")
    response.headers["X-Data-Age"] = s["computed_at"]
    return present_money(s)


@router.get("/blocks/{block_id}/summary")
async def block_summary(block_id: str, response: Response, user: dict = Depends(require("masters.project.view"))):
    from deps import ensure_project_access
    from services.read_model_state import shared_pending
    from services.read_models import refresh_block
    from utils import get_or_404

    await get_or_404(db.blocks, block_id, "Block", cm("blocks", user["company_id"]))  # WPF
    s = (
        None
        if await shared_pending(f"b:{block_id}")
        else await db.block_summaries.find_one({"block_id": block_id}, {"_id": 0})
    )
    s = s or await refresh_block(block_id)
    if not s:
        from utils import ApiError

        raise ApiError(404, "Block not found", "NOT_FOUND")
    ensure_project_access(user, s["project_id"])
    response.headers["X-Data-Age"] = s["computed_at"]
    return present_money(s)


@router.get("/customers/{customer_id}/summary")
async def customer_summary(customer_id: str, response: Response, user: dict = Depends(require("sales.customer.view"))):
    from services.read_model_state import shared_pending
    from services.read_models import refresh_customer
    from utils import get_or_404

    await get_or_404(db.customers, customer_id, "Customer", cm("customers", user["company_id"]))  # WPF
    s = (
        None
        if await shared_pending(f"c:{customer_id}")
        else await db.customer_summaries.find_one(
            {"customer_id": customer_id, "company_id": user["company_id"]}, {"_id": 0}
        )
    )
    s = s or await refresh_customer(customer_id)
    if not s:
        from utils import ApiError

        raise ApiError(404, "Customer not found", "NOT_FOUND")
    response.headers["X-Data-Age"] = s["computed_at"]
    return present_money(s)


@router.post("/admin/recompute-read-models")
async def recompute(user: dict = Depends(require("admin.data.recompute"))):
    return await recompute_all()
