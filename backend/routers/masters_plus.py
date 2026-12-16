"""Phase M: Construction Stage Plans (named, per tower), structured Payment Plans (project+tower, % per stage), Where-used, Construction-update preview."""

import re
from typing import Literal

from fastapi import APIRouter, Depends, Request
from pydantic import Field

from db import db
from deps import ensure_project_access, require
from routers.construction import ensure_block_stages, legacy_milestones
from services.money import present_money
from utils import ApiError, StrictModel, base_doc, client_ip, get_or_404, now_iso, write_audit

router = APIRouter(tags=["masters-plus"])


class StagePlanIn(StrictModel):
    name: str = Field(min_length=2, max_length=80)
    project_id: str
    block_id: str
    stage_ids: list[str] = Field(min_length=1)
    display_name: str | None = Field(default=None, max_length=80)  # 3P: the plan's own name ("Olive stage plan")
    version: int | None = None


class CopyIn(StrictModel):
    block_ids: list[str] = Field(min_length=1)


class PlanRow(StrictModel):
    stage_id: str
    percent: float = Field(ge=0, le=100)
    due_when: Literal["booking", "stage"] | None = None  # 3D REQ-604: None = by stage name ("…booking" → on booking)


def bills_on_booking(st: dict, due_when: str | None) -> bool:
    if st.get("auto_complete_on_booking") or st.get("code") == "BOOKING":
        return True
    return due_when == "booking" if due_when else "booking" in (st.get("name") or "").lower()


class StructuredPlanIn(StrictModel):
    name: str = Field(min_length=2, max_length=80)
    project_id: str
    block_id: str
    stage_plan_id: str
    rows: list[PlanRow] = Field(min_length=1)
    applies_percent_to: str = "BOTH_BUCKETS"
    grace_days: int = Field(default=0, ge=0, le=365)
    due_days: int = Field(default=15, ge=0, le=365)
    advanced: list[
        dict
    ] = []  # optional DAYS_AFTER_BOOKING / ON_DATE installments (kept behind the Advanced disclosure)


async def _stages(company_id: str) -> dict:
    return {s["id"]: s for s in await db.construction_stages.find({"company_id": company_id}, {"_id": 0}).to_list(None)}


async def _apply_sequence(block: dict, stage_ids: list[str], stages: dict):
    """Set the tower's stage sequence from a plan, preserving completed records; the engine reads blocks.construction_stages."""
    existing = {s["stage_id"]: s for s in (block.get("construction_stages") or [])}
    seq_doc, recs = [], []
    for i, sid in enumerate(stage_ids, 1):
        s = stages[sid]
        seq_doc.append({"stage_id": sid, "seq": i})
        old = existing.get(sid) or {"status": "Pending"}
        recs.append(
            {
                **old,
                "stage_id": sid,
                "seq": i,
                "name": s["name"],
                "code": s.get("code"),
                "is_possession": bool(s.get("is_possession")),
            }
        )
    done = sum(1 for r in recs if r["status"] == "Completed")
    await db.blocks.update_one(
        {"id": block["id"]},
        {
            "$set": {
                "construction_stage_sequence": seq_doc,
                "construction_stages": recs,
                "milestones": legacy_milestones(recs),
                "construction_percent": round(done * 100 / len(recs)),
                "updated_at": now_iso(),
            },
            "$unset": {"stage_plan_pending": ""},
            "$inc": {"version": 1},
        },
    )


async def stage_where_used(stage_id: str, company_id: str) -> dict:
    plans = await db.construction_stage_plans.find(
        {"company_id": company_id, "is_active": True, "stage_ids": stage_id},
        {"_id": 0, "id": 1, "name": 1, "block_name": 1},
    ).to_list(None)
    pplans = await db.payment_plans.find(
        {"company_id": company_id, "is_active": True, "installments.trigger_stage_id": stage_id},
        {"_id": 0, "id": 1, "name": 1},
    ).to_list(None)
    blocks = await db.blocks.find(
        {
            "company_id": company_id,
            "construction_stages": {"$elemMatch": {"stage_id": stage_id, "status": "Completed"}},
        },
        {"_id": 0, "id": 1, "name": 1, "project_name": 1},
    ).to_list(None)
    bookings = await db.bookings.count_documents(
        {"company_id": company_id, "status": "Active", "payment_plan_snapshot.installments.trigger_stage_id": stage_id}
    )
    refs = (
        [{"type": "stage_plan", "id": p["id"], "label": p["name"]} for p in plans]
        + [{"type": "payment_plan", "id": p["id"], "label": p["name"]} for p in pplans]
        + [
            {"type": "tower_completed", "id": b["id"], "label": f"{b.get('project_name', '')} {b['name']}"}
            for b in blocks
        ]
    )
    return {"count": len(refs) + bookings, "references": refs, "active_bookings": bookings}


# ---------------- Construction Stage master extras ----------------
@router.get("/master/construction-stages/{stage_id}/where-used")
async def stage_usage(stage_id: str, user: dict = Depends(require("masters.construction_stage.view"))):
    await get_or_404(db.construction_stages, stage_id, "Stage", {"company_id": user["company_id"]})
    return await stage_where_used(stage_id, user["company_id"])


# ---------------- Stage plans ----------------
@router.get("/stage-plans")
async def list_stage_plans(
    project_id: str | None = None, block_id: str | None = None, user: dict = Depends(require("masters.stage_plan.view"))
):
    if project_id:
        ensure_project_access(user, project_id)  # WPS: a project outside the scope is 404
    from services.stage_plan_migration import ensure_booking_stage

    await ensure_booking_stage(user["company_id"])
    q = {
        "company_id": user["company_id"],
        **({"project_id": project_id} if project_id else {}),
        **({"block_id": block_id} if block_id else {}),
    }
    items = await db.construction_stage_plans.find(q, {"_id": 0}).sort("name", 1).to_list(500)
    stages = await _stages(user["company_id"])
    for it in items:
        it["stages"] = [
            {"stage_id": s, "seq": i + 1, "name": stages.get(s, {}).get("name")} for i, s in enumerate(it["stage_ids"])
        ]
    return {"items": items, "total": len(items)}


@router.get("/stage-plans/{plan_id}")
async def get_stage_plan(plan_id: str, user: dict = Depends(require("masters.stage_plan.view"))):
    p = await get_or_404(db.construction_stage_plans, plan_id, "Stage plan", {"company_id": user["company_id"]})
    stages = await _stages(user["company_id"])
    return {
        **p,
        "stages": [
            {"stage_id": s, "seq": i + 1, "name": stages.get(s, {}).get("name")} for i, s in enumerate(p["stage_ids"])
        ],
    }


@router.get("/stage-plans/{plan_id}/where-used")
async def stage_plan_usage(plan_id: str, user: dict = Depends(require("masters.stage_plan.view"))):
    p = await get_or_404(db.construction_stage_plans, plan_id, "Stage plan", {"company_id": user["company_id"]})
    pplans = await db.payment_plans.find(
        {"stage_plan_id": plan_id, "is_active": True}, {"_id": 0, "id": 1, "name": 1}
    ).to_list(None)
    blk = await db.blocks.find_one({"id": p["block_id"]}, {"_id": 0, "construction_stages": 1})
    done = [s["name"] for s in (blk or {}).get("construction_stages") or [] if s["status"] == "Completed"]
    bookings = await db.bookings.count_documents({"block_id": p["block_id"], "status": "Active"})
    return {
        "count": len(pplans) + len(done),
        "references": [{"type": "payment_plan", "id": x["id"], "label": x["name"]} for x in pplans]
        + [{"type": "completed_stage", "id": n, "label": n} for n in done],
        "active_bookings": bookings,
    }


async def _validate_plan(body: StagePlanIn, user: dict, exclude_id: str | None = None) -> tuple[dict, dict]:
    block = await get_or_404(
        db.blocks, body.block_id, "Tower", {"company_id": user["company_id"], "project_id": body.project_id}
    )
    ensure_project_access(user, body.project_id)
    stages = await _stages(user["company_id"])
    if len(set(body.stage_ids)) != len(body.stage_ids):
        raise ApiError(422, "A stage cannot appear twice in a plan", "VALIDATION_ERROR", {"field": "stage_ids"})
    missing = [s for s in body.stage_ids if s not in stages]
    if missing:
        raise ApiError(422, "Unknown stage in plan", "VALIDATION_ERROR", {"field": "stage_ids", "missing": missing})
    dup = await db.construction_stage_plans.find_one(
        {
            "company_id": user["company_id"],
            "project_id": body.project_id,
            "block_id": body.block_id,
            "is_active": True,
            "id": {"$ne": exclude_id},
        },
        {"_id": 0, "id": 1, "name": 1},
    )
    return block, stages | {"__dup__": dup} if dup else stages


async def _guard_stage_edit(block: dict, old_ids: list[str], new_ids: list[str], stages: dict, plan_id: str | None):
    """3P REQ-562/563: completed stages can't be removed or moved; a stage used by this tower's payment plan can't be removed."""
    done = [s["stage_id"] for s in block.get("construction_stages") or [] if s.get("status") == "Completed"]
    if any(sid not in new_ids or new_ids.index(sid) != old_ids.index(sid) for sid in done if sid in old_ids):
        raise ApiError(409, "Completed stages can't be removed or moved", "STAGE_LOCKED", {"stages": done})
    for sid in [s for s in old_ids if s not in new_ids]:
        q = {"is_active": True, "installments.trigger_stage_id": sid}
        q["$or"] = [{"block_id": block["id"]}] + ([{"stage_plan_id": plan_id}] if plan_id else [])
        used = await db.payment_plans.find_one(q, {"_id": 0, "name": 1})
        if used:
            raise ApiError(
                409,
                f"Used by payment plan {used['name']} — change the plan first",
                "STAGE_IN_USE",
                {"stages": [stages.get(sid, {}).get("name")], "plan": used["name"]},
            )


@router.post("/stage-plans", status_code=201)
async def create_stage_plan(
    body: StagePlanIn, request: Request, user: dict = Depends(require("masters.stage_plan.create"))
):
    block, stages = await _validate_plan(body, user)
    if "__dup__" in stages:
        raise ApiError(
            409,
            f"{block['name']} already has a stage plan — editing it",
            "STAGE_PLAN_EXISTS",
            {"existing_id": stages["__dup__"]["id"]},
        )
    await _guard_stage_edit(
        block, [s["stage_id"] for s in block.get("construction_stages") or []], body.stage_ids, stages, None
    )
    project = await db.projects.find_one({"id": body.project_id}, {"_id": 0, "name": 1})
    doc = {
        **base_doc(user, user["company_id"]),
        "name": body.name.strip(),
        **({"display_name": body.display_name.strip()} if body.display_name else {}),
        "project_id": body.project_id,
        "project_name": (project or {}).get("name"),
        "block_id": body.block_id,
        "block_name": block["name"],
        "stage_ids": body.stage_ids,
        "is_active": True,
    }
    await db.construction_stage_plans.insert_one(doc)
    await _apply_sequence(block, body.stage_ids, stages)
    doc.pop("_id", None)
    await write_audit(
        user,
        "stage_plan.create",
        "stage_plan",
        doc["id"],
        after={"name": doc["name"], "tower": block["name"], "stages": [stages[s]["name"] for s in body.stage_ids]},
        ip=client_ip(request),
    )
    return doc


@router.patch("/stage-plans/{plan_id}")
async def update_stage_plan(
    plan_id: str, body: StagePlanIn, request: Request, user: dict = Depends(require("masters.stage_plan.edit"))
):
    before = await get_or_404(db.construction_stage_plans, plan_id, "Stage plan", {"company_id": user["company_id"]})
    if body.version is not None and body.version != before.get("version", 1):
        raise ApiError(409, "Changed by someone else — reload", "VERSION_CONFLICT")
    block, stages = await _validate_plan(body, user, exclude_id=plan_id)
    stages.pop("__dup__", None)
    await _guard_stage_edit(block, before["stage_ids"], body.stage_ids, stages, plan_id)
    dn = None if body.display_name is None else body.display_name.strip()  # '' clears it
    await db.construction_stage_plans.update_one(
        {"id": plan_id},
        {
            **({"$unset": {"display_name": ""}} if dn == "" else {}),
            "$set": {
                "name": body.name.strip(),
                "stage_ids": body.stage_ids,
                "updated_at": now_iso(),
                **({"display_name": dn} if dn else {}),
            },
            "$inc": {"version": 1},
        },
    )
    await _apply_sequence(block, body.stage_ids, stages)
    after = await db.construction_stage_plans.find_one({"id": plan_id}, {"_id": 0})
    await write_audit(
        user,
        "stage_plan.update",
        "stage_plan",
        plan_id,
        before={"name": before["name"], "stages": [stages.get(s, {}).get("name") for s in before["stage_ids"]]},
        after={"name": after["name"], "stages": [stages[s]["name"] for s in body.stage_ids]},
        ip=client_ip(request),
    )
    return after


@router.delete("/stage-plans/{plan_id}")
async def deactivate_stage_plan(
    plan_id: str, request: Request, user: dict = Depends(require("masters.stage_plan.delete"))
):
    p = await get_or_404(db.construction_stage_plans, plan_id, "Stage plan", {"company_id": user["company_id"]})
    used = await stage_plan_usage(plan_id, user)
    if used["count"]:
        raise ApiError(
            409, f"Stage plan is in use ({used['count']} references). Remove the payment plans first.", "IN_USE", used
        )
    await db.construction_stage_plans.update_one(
        {"id": plan_id}, {"$set": {"is_active": False, "updated_at": now_iso()}}
    )
    await write_audit(
        user,
        "stage_plan.deactivate",
        "stage_plan",
        plan_id,
        before={"is_active": True},
        after={"is_active": False, "name": p["name"]},
        ip=client_ip(request),
    )
    return {"ok": True}


@router.post("/stage-plans/{plan_id}/copy", status_code=201)
async def copy_stage_plan(
    plan_id: str, body: CopyIn, request: Request, user: dict = Depends(require("masters.stage_plan.create"))
):
    src = await get_or_404(db.construction_stage_plans, plan_id, "Stage plan", {"company_id": user["company_id"]})
    out = []
    for bid in body.block_ids:
        blk = await get_or_404(db.blocks, bid, "Tower", {"project_id": src["project_id"]})
        if await db.construction_stage_plans.find_one({"block_id": bid, "is_active": True}):
            continue
        out.append(
            await create_stage_plan(
                StagePlanIn(
                    name=f"{src['name']} — {blk['name']}",
                    project_id=src["project_id"],
                    block_id=bid,
                    stage_ids=src["stage_ids"],
                ),
                request,
                user,
            )
        )
    return {"items": out, "copied": len(out)}


# ---------------- Structured payment plans (project + tower, % per stage) ----------------
@router.get("/payment-plans/structured")
async def list_structured(
    project_id: str | None = None,
    block_id: str | None = None,
    user: dict = Depends(require("masters.payment_plan.view")),
):
    if project_id:
        ensure_project_access(user, project_id)  # WPS: a project outside the scope is 404
    q = {
        "company_id": user["company_id"],
        "is_active": True,
        **({"project_id": project_id} if project_id else {}),
        **({"block_id": block_id} if block_id else {}),
    }
    items = await db.payment_plans.find(q, {"_id": 0}).sort("name", 1).to_list(500)
    return {"items": items, "total": len(items)}


@router.post("/payment-plans/structured", status_code=201)
async def create_structured(
    body: StructuredPlanIn, request: Request, user: dict = Depends(require("masters.payment_plan.create"))
):
    sp = await get_or_404(
        db.construction_stage_plans,
        body.stage_plan_id,
        "Stage plan",
        {"company_id": user["company_id"], "project_id": body.project_id, "block_id": body.block_id},
    )
    ensure_project_access(user, body.project_id)
    stages = await _stages(user["company_id"])
    ids = [r.stage_id for r in body.rows]
    if len(set(ids)) != len(ids):
        raise ApiError(
            422,
            "The same stage cannot appear twice",
            "VALIDATION_ERROR",
            {"field": "rows", "duplicate": [s for s in ids if ids.count(s) > 1][0]},
        )
    outside = [s for s in ids if s not in sp["stage_ids"]]
    if outside:
        raise ApiError(
            422,
            f"Stage {stages.get(outside[0], {}).get('name', outside[0])} is not in {sp.get('block_name')}'s stage plan",
            "VALIDATION_ERROR",
            {"field": "rows", "stage_ids": outside},
        )
    total = round(sum(r.percent for r in body.rows) + sum(float(a.get("percent") or 0) for a in body.advanced), 2)
    if total != 100.0:
        raise ApiError(
            422,
            f"Percentages must total exactly 100.00% (currently {total:.2f}%)",
            "VALIDATION_ERROR",
            {"field": "rows", "total": total},
        )
    if await db.payment_plans.find_one(
        {
            "company_id": user["company_id"],
            "project_id": body.project_id,
            "block_id": body.block_id,
            "is_active": True,
            "name": {"$regex": f"^{body.name.strip()}$", "$options": "i"},
        }
    ):
        raise ApiError(
            409,
            "A payment plan with this name already exists for this project & tower",
            "DUPLICATE_NAME",
            {"field": "name"},
        )
    order = {s: i for i, s in enumerate(sp["stage_ids"])}
    installments, seq = [], 0
    for r in sorted(body.rows, key=lambda r: order[r.stage_id]):
        if r.percent <= 0:
            continue
        seq += 1
        st = stages[r.stage_id]
        booking_stage = bills_on_booking(st, r.due_when)
        installments.append(
            {
                "seq": seq,
                "name": st["name"],
                "percent": r.percent,
                "trigger_type": "ON_BOOKING" if booking_stage else "ON_STAGE",
                "trigger_days": None,
                "trigger_stage_id": None if booking_stage else r.stage_id,
                "trigger_stage_name": None if booking_stage else st["name"],
                "trigger_date": None,
                "due_days": body.due_days,
                "notes": None,
            }
        )
    for a in body.advanced:
        seq += 1
        installments.append(
            {
                "seq": seq,
                "name": a.get("name") or a["trigger_type"].replace("_", " ").title(),
                "percent": float(a["percent"]),
                "trigger_type": a["trigger_type"],
                "trigger_days": a.get("trigger_days"),
                "trigger_stage_id": None,
                "trigger_date": a.get("trigger_date"),
                "due_days": body.due_days,
                "notes": None,
            }
        )
    if not installments:
        raise ApiError(422, "At least one row with a percentage is required", "VALIDATION_ERROR", {"field": "rows"})
    block = await db.blocks.find_one({"id": body.block_id}, {"_id": 0, "name": 1})
    project = await db.projects.find_one({"id": body.project_id}, {"_id": 0, "name": 1})
    plan = {
        **base_doc(user, user["company_id"]),
        "name": body.name.strip(),
        "code": body.name.strip().upper().replace(" ", "_")[:40],
        "description": f"{(project or {}).get('name')} · {(block or {}).get('name')} · stage plan {sp['name']}",
        "plan_type": "CLP",
        "installments": installments,
        "applies_percent_to": body.applies_percent_to,
        "grace_days": body.grace_days,
        "is_active": True,
        "project_id": body.project_id,
        "block_id": body.block_id,
        "stage_plan_id": sp["id"],
        "stage_plan_name": sp["name"],
        "one_tower": True,  # 3P: belongs to exactly this tower
    }
    await db.payment_plans.insert_one(plan)
    asg = {
        **base_doc(user, user["company_id"]),
        "payment_plan_id": plan["id"],
        "plan_name": plan["name"],
        "plan_code": plan["code"],
        "project_id": body.project_id,
        "project_name": (project or {}).get("name"),
        "block_id": body.block_id,
        "block_name": (block or {}).get("name"),
        "is_default": False,
        "is_active": True,
        "effective_from": None,
        "effective_to": None,
    }
    await db.payment_plan_assignments.insert_one(asg)
    plan.pop("_id", None)
    await write_audit(
        user,
        "payment_plan.create",
        "payment_plan",
        plan["id"],
        after={
            "name": plan["name"],
            "tower": (block or {}).get("name"),
            "stage_plan": sp["name"],
            "rows": [(i["name"], i["percent"]) for i in installments],
        },
        ip=client_ip(request),
    )
    return plan


class TowerPlanIn(StrictModel):
    block_id: str
    name: str = Field(min_length=2, max_length=80)
    rows: list[PlanRow] = []
    advanced: list[dict] = []


class TowerPlansIn(StrictModel):
    project_id: str
    plans: list[TowerPlanIn] = Field(min_length=1)
    due_days: int = Field(default=15, ge=0, le=365)


@router.post("/tower-payment-plans", status_code=201)
async def create_tower_plans(
    body: TowerPlansIn, request: Request, user: dict = Depends(require("masters.payment_plan.create"))
):
    """3P REQ-568…579: one separate plan per selected tower, each attached only to that tower; all checked before any save."""
    ensure_project_access(user, body.project_id)
    stages = await _stages(user["company_id"])
    ready = []
    for t in body.plans:
        block = await get_or_404(
            db.blocks, t.block_id, "Tower", {"company_id": user["company_id"], "project_id": body.project_id}
        )
        sp = await db.construction_stage_plans.find_one({"block_id": block["id"], "is_active": True}, {"_id": 0})
        if not sp:
            raise ApiError(422, f"{block['name']} has no stage plan yet — Create stage plan", "STAGE_PLAN_REQUIRED")
        bad = [r.stage_id for r in t.rows if r.stage_id not in sp["stage_ids"]]
        if bad:
            raise ApiError(
                422,
                f"Stage {stages.get(bad[0], {}).get('name', bad[0])} is not in {block['name']}'s stage plan",
                "STAGE_NOT_IN_PLAN",
                {"block_id": block["id"]},
            )
        total = round(sum(r.percent for r in t.rows) + sum(float(a.get("percent") or 0) for a in t.advanced), 2)
        if total != 100.0:
            short = round(100 - total, 2)
            raise ApiError(
                422,
                f"{block['name']}: {total:g} % — {'add' if short > 0 else 'remove'} {abs(short):g} %",
                "VALIDATION_ERROR",
                {"block_id": block["id"], "total": total},
            )
        if await db.payment_plans.find_one(
            {
                "block_id": block["id"],
                "is_active": True,
                "name": {"$regex": f"^{re.escape(t.name.strip())}$", "$options": "i"},
            },
            {"_id": 1},
        ):
            raise ApiError(
                409,
                f"{block['name']} already has a plan named {t.name.strip()}",
                "DUPLICATE_NAME",
                {"block_id": block["id"]},
            )
        ready.append((t, block, sp))
    if len({t.block_id for t, _, _ in ready}) != len(ready):
        raise ApiError(422, "Pick each tower once", "VALIDATION_ERROR")
    out = []
    for t, block, sp in ready:
        had_default = await db.payment_plan_assignments.find_one(
            {"block_id": block["id"], "is_active": True, "is_default": True}, {"_id": 1}
        )
        plan = await create_structured(
            StructuredPlanIn(
                name=t.name.strip(),
                project_id=body.project_id,
                block_id=block["id"],
                stage_plan_id=sp["id"],
                rows=[r for r in t.rows if r.percent > 0] or t.rows,
                advanced=t.advanced,
                due_days=body.due_days,
            ),
            request,
            user,
        )
        if not had_default:
            await db.payment_plan_assignments.update_one(
                {"payment_plan_id": plan["id"], "block_id": block["id"], "is_active": True},
                {"$set": {"is_default": True}},
            )
        out.append({**plan, "block_name": block["name"], "is_default": not had_default})
    return {"items": out, "created": len(out)}


@router.get("/payment-plans/{plan_id}/where-used")
async def payment_plan_usage(plan_id: str, user: dict = Depends(require("masters.payment_plan.view"))):
    await get_or_404(db.payment_plans, plan_id, "Payment plan", {"company_id": user["company_id"]})
    bks = await db.bookings.find(
        {"payment_plan_id": plan_id}, {"_id": 0, "id": 1, "booking_number": 1, "status": 1}
    ).to_list(200)
    asg = await db.payment_plan_assignments.find(
        {"payment_plan_id": plan_id, "is_active": True}, {"_id": 0, "id": 1, "project_name": 1, "block_name": 1}
    ).to_list(None)
    return {
        "count": len(bks) + len(asg),
        "references": [
            {"type": "booking", "id": b["id"], "label": f"{b['booking_number']} ({b['status']})"} for b in bks
        ]
        + [
            {
                "type": "assignment",
                "id": a["id"],
                "label": f"{a.get('project_name')} {a.get('block_name') or '(all towers)'}",
            }
            for a in asg
        ],
    }


# ---------------- Construction update: preview ----------------
@router.get("/blocks/{block_id}/stages/{stage_id}/preview")
async def preview_stage_completion(
    block_id: str, stage_id: str, user: dict = Depends(require("construction.update.view"))
):
    """What 'Mark completed' will raise: per Active booking, the ON_STAGE installments of every pending stage up to and including this one."""
    block = await get_or_404(db.blocks, block_id, "Block", {"company_id": user["company_id"]})
    stages = await ensure_block_stages(block)
    target = next((s for s in stages if s["stage_id"] == stage_id), None)
    if not target:
        raise ApiError(404, "Stage is not in this tower's plan", "NOT_FOUND")
    will_mark = [s for s in stages if s["seq"] <= target["seq"] and s["status"] != "Completed"]
    mark_ids = {s["stage_id"] for s in will_mark}
    from services.dues_engine import _possession_stage, preview_raise

    possession = (_possession_stage({"construction_stages": stages}) or {}).get("stage_id") in mark_ids
    rows, cash, acct, other = [], 0, 0, 0
    # 3D: the whole booking, so the billing rule (P5-first etc.) is applied exactly as the posting will
    bks = await db.bookings.find({"block_id": block_id, "status": "Active"}, {"_id": 0}).to_list(None)
    raised_by: dict = {}  # 3I: one read of the tower's bills, not one per booking
    async for d in db.demands.find(
        {"booking_id": {"$in": [b["id"] for b in bks]}, "voided": {"$ne": True}},
        {"_id": 0, "booking_id": 1, "installment_seq": 1},
    ):
        raised_by.setdefault(d["booking_id"], set()).add(d.get("installment_seq"))
    for b in bks:
        raised = raised_by.get(b["id"], set())
        ins = [
            i
            for i in (b.get("payment_plan_snapshot") or {}).get("installments", [])
            if i["trigger_type"] == "ON_STAGE" and i.get("trigger_stage_id") in mark_ids and i["seq"] not in raised
        ]
        if not ins:
            continue
        c, a, o = await preview_raise(b, ins, possession)  # the posting's own maths (services/dues_engine.py)
        cash, acct, other = cash + c, acct + a, other + o
        rows.append(
            {
                "booking_id": b["id"],
                "booking_number": b["booking_number"],
                "customer_name": b.get("customer_name"),
                "plan_name": (b.get("payment_plan_snapshot") or {}).get("name"),
                "installments": [i["name"] for i in ins],
                "cash_paise": c,
                "account_paise": a,
                "installment_paise": c + a,
                "other_charges_paise": o,
                "total_paise": c + a + o,
            }
        )
    sp = await db.construction_stage_plans.find_one({"block_id": block_id, "is_active": True}, {"_id": 0, "name": 1})
    active = await db.bookings.count_documents({"block_id": block_id, "status": "Active"})
    reason = None
    if not rows:
        names = " / ".join(s["name"] for s in will_mark) or target["name"]
        reason = (
            f"No payment plan on this tower has an installment on {names} — 0 dues will be raised ({active} active "
            f"booking{'s' if active != 1 else ''})"
        )
    return present_money(
        {
            "stage": {"stage_id": target["stage_id"], "name": target["name"], "seq": target["seq"]},
            "will_mark": [{"stage_id": s["stage_id"], "name": s["name"]} for s in will_mark],
            "stage_plan_name": (sp or {}).get("name"),
            "bookings": rows,
            "bookings_count": len(rows),
            "active_bookings": active,
            "no_dues_reason": reason,
            "cash_paise": cash,
            "account_paise": acct,
            "installment_paise": cash + acct,
            "other_charges_paise": other,
            "total_paise": cash + acct + other,
        }
    )
