"""Phase A1: Powerful reports · Financials API. Read-only: every figure comes from reports_powerful (ledger summary +
services.definitions). Saved views are the only write (the viewer's own filter sets)."""

import re
import uuid

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from db import db
from deps import require_any
from reports_powerful import base as B
from reports_powerful import fin1, fin2, fin3
from services import jewels
from utils import ApiError, client_ip, now_iso, write_audit

router = APIRouter(prefix="/powerful", tags=["powerful-reports"])
VIEW = require_any("reports.project_statement.view", "reports.outstanding.view")
REPORTS = [
    {"code": "FIN-1", "name": "Money Position", "question": "Where is all our money right now?", "ready": True},
    {
        "code": "FIN-2",
        "name": "Collections",
        "question": "How much came in, when, how, and into which bank?",
        "ready": True,
    },
    {"code": "FIN-3", "name": "Dues & Ageing", "question": "Who owes what, and for how long?", "ready": True},
    {"code": "FIN-4", "name": "GST Register", "question": "What GST did we bill, by rate and month?", "ready": False},
    {
        "code": "FIN-5",
        "name": "Cash-flow Forecast",
        "question": "What money should come in over the next 12 months?",
        "ready": False,
    },
]
BUILDERS = {"FIN-1": fin1.build, "FIN-2": fin2.build, "FIN-3": fin3.build}
DAY = r"^\d{4}-\d{2}-\d{2}$"


class Filters(BaseModel):
    projects: list[str] = []
    towers: list[str] = []
    flat_types: list[str] = []
    floor_bands: list[str] = []
    facing: list[str] = []
    customer_type: list[str] = []
    sales: list[str] = []
    statuses: list[str] = []
    modes: list[str] = []
    banks: list[str] = []
    clearing: list[str] = []
    received_by: list[str] = []
    as_of: str | None = Field(default=None, pattern=DAY)
    from_date: str | None = Field(default=None, pattern=DAY)
    to_date: str | None = Field(default=None, pattern=DAY)


class RunBody(BaseModel):
    filters: Filters = Field(default_factory=Filters)


class DrillBody(RunBody):
    by: str = Field(pattern="^(tower|project|all|day|bank|mode|kind|band|booking|flow)$")
    id: str | None = None


class ViewBody(BaseModel):
    report: str = Field(pattern="^FIN-[1-5]$")
    name: str = Field(min_length=1, max_length=60)
    filters: Filters
    tab: str | None = None


P5_KEY = re.compile(r"p5|cash", re.IGNORECASE)


def _strip_p5(x, account_only: bool):
    """Q-131: an Account-only viewer gets no P5 / cash key at all, not even a zero."""
    if not account_only:
        return x
    if isinstance(x, dict):
        return {k: _strip_p5(v, True) for k, v in x.items() if not P5_KEY.search(k)}
    if isinstance(x, list):
        return [_strip_p5(v, True) for v in x]
    return x


@router.get("/meta")
async def meta(user: dict = Depends(VIEW)):
    """Filter options from real data, the stored jewel of every project and tower, and the viewer's P5 rule."""
    cid = user["company_id"]
    p5 = B.sees_p5(user)
    lk = await B.lookups(cid)
    ja = await jewels.assignments(cid)
    flats = await db.flats.find({"company_id": cid}, {"_id": 0, "flat_type_code": 1, "facing": 1}).to_list(None)
    sales = await db.bookings.distinct("sales_user_id", {"company_id": cid})
    modes = await db.payments.aggregate(
        [
            {"$match": {"company_id": cid}},
            {"$group": {"_id": "$payment_mode_code", "name": {"$first": "$payment_mode_name"}}},
            {"$sort": {"_id": 1}},
        ]
    ).to_list(None)
    banks = await db.payments.distinct("bank_account_name", {"company_id": cid, "payment_mode_code": {"$ne": "CASH"}})
    receivers = await db.payments.distinct("received_by", {"company_id": cid})
    return {
        "reports": REPORTS,
        "account_only": not p5,
        "palette": jewels.PALETTE,
        "meaning": jewels.MEANING,
        "projects": [
            {"id": p["id"], "code": p["code"], "name": p["name"], "jewel": ja["project"].get(p["id"])}
            for p in sorted(lk["projects"].values(), key=lambda p: p["code"])
        ],
        "towers": [
            {"id": b["id"], "name": b["name"], "project_id": b["project_id"], "jewel": ja["tower"].get(b["id"])}
            for b in sorted(
                lk["blocks"].values(),
                key=lambda b: (
                    lk["projects"].get(b["project_id"], {}).get("code", ""),
                    b.get("position") or 0,
                    b["name"],
                ),
            )
        ],
        "flat_types": sorted({(x.get("flat_type_code") or "—").split("-")[0] for x in flats}),
        "floor_bands": [n for n, _, _ in B.FLOOR_BANDS],
        "facing": sorted({x.get("facing") or "—" for x in flats}),
        "customer_type": ["Regular", "Family"],
        "statuses": ["Active", "Completed", "Cancelled"],
        "sales": [{"id": s, "name": lk["users"].get(s, "—")} for s in sales if s],
        "modes": [
            {"id": m["_id"], "name": "P5 mode" if m["_id"] == fin2.P5_MODE else m["name"]}
            for m in modes
            if m["_id"] and (p5 or m["_id"] != fin2.P5_MODE)
        ],
        "banks": sorted({b or "Unassigned" for b in banks}),
        "clearing": list(fin2.CLEARING),
        "received_by": [{"id": u, "name": lk["users"].get(u, "—")} for u in receivers if u],
    }


async def _run(code: str, user: dict, f: Filters) -> dict:
    if code not in BUILDERS:
        raise ApiError(404, f"{code} is not built yet", "NOT_FOUND")
    fd = f.model_dump()
    today = fin1.clock.today().isoformat()
    if any((fd.get(k) or "") > today for k in ("as_of", "to_date")):
        raise ApiError(422, "As-of date cannot be in the future", "VALIDATION_ERROR")
    if fd.get("from_date") and fd.get("to_date") and fd["from_date"] > fd["to_date"]:
        raise ApiError(422, "From date is after the to date", "VALIDATION_ERROR")
    return await BUILDERS[code](user, fd)


@router.post("/fin/{code}")
async def run(code: str, body: RunBody, user: dict = Depends(VIEW)):
    out = await _run(code, user, body.filters)
    out.pop("items", None)
    return _strip_p5(out, out["account_only"])


@router.post("/fin/{code}/drill")
async def drill(code: str, body: DrillBody, user: dict = Depends(VIEW)):
    """The booking rows behind a card, tower or project figure (same rows the totals were summed from)."""
    out = await _run(code, user, body.filters)
    key = {"tower": "tower_id", "project": "project_id", "all": None}.get(body.by, f"k_{body.by}")
    rows = [r for r in out["items"] if not key or r.get(key) == body.id]
    rows.sort(key=lambda r: -r.get("_sort", r.get("due", 0)))
    return _strip_p5({"rows": rows, "count": len(rows)}, out["account_only"])


@router.get("/views")
async def list_views(report: str, user: dict = Depends(VIEW)):
    return await db.powerful_views.find(
        {"company_id": user["company_id"], "user_id": user["id"], "report": report}, {"_id": 0}
    ).to_list(50)


@router.post("/views")
async def save_view(body: ViewBody, request: Request, user: dict = Depends(VIEW)):
    doc = {
        "id": str(uuid.uuid4()),
        "company_id": user["company_id"],
        "user_id": user["id"],
        **body.model_dump(),
        "created_at": now_iso(),
    }
    await db.powerful_views.insert_one(dict(doc))
    await write_audit(
        user, "powerful.view.save", "powerful_view", doc["id"], after={"name": body.name}, ip=client_ip(request)
    )
    return doc


@router.delete("/views/{view_id}")
async def delete_view(view_id: str, request: Request, user: dict = Depends(VIEW)):
    r = await db.powerful_views.delete_one({"id": view_id, "company_id": user["company_id"], "user_id": user["id"]})
    if not r.deleted_count:
        raise ApiError(404, "Saved view not found", "NOT_FOUND")
    await write_audit(user, "powerful.view.delete", "powerful_view", view_id, ip=client_ip(request))
    return {"ok": True}
