"""Phase 3J-A — Masters → "Flat cost & parking": the only editor of a flat's cost (REQ-386…398, 422)."""

from typing import Literal

from fastapi import APIRouter, Depends, Request
from pydantic import Field

from core.company_scope import company_match as cm
from db import db
from deps import ensure_project_access, require, require_any
from services import price_model as PM
from services import pricing as P
from services.flat_area import type_area_db
from utils import ApiError, StrictModel, get_or_404, now_iso, write_audit

router = APIRouter(prefix="/flat-cost", tags=["flat-cost"])
LOCK_MSG = "Booked — change the price through the booking's agreement revision"
NO_TIMING = ("PARKING", "MAINT", "MAINT_DEPOSIT", "GST", "BOUNCE")


class FlatLine(StrictModel):
    mode: Literal["per_sqft", "fixed"]
    rate: float | None = Field(default=None, ge=0)
    amount: int | None = Field(default=None, ge=0)


class CostLine(FlatLine):  # REQ-439: optional GST preset, off by default
    gst_on: bool = False
    gst_percent: float | None = Field(default=None, ge=0, le=28)


class OtherLine(CostLine):
    charge_type_id: str


class CostIn(StrictModel):
    flat: FlatLine
    parking: CostLine | None = None
    maintenance: CostLine | None = None
    others: list[OtherLine] = []
    version: int | None = None


class ApplyManyIn(StrictModel):
    flat_ids: list[str] = Field(min_length=1, max_length=500)
    cost: CostIn
    confirm: bool = False


class GstSwitch(StrictModel):
    on: bool
    percent: float | None = None


class PriceIn(StrictModel):
    discount_mode: Literal["per_sqft", "total"] = "total"
    discount_rate: float | None = Field(default=None, ge=0)
    discount_total: int | None = Field(default=None, ge=0)
    p5: int | None = Field(default=None, ge=0)
    account: int | None = Field(default=None, ge=0)
    gst_account_percent: float | None = None
    gst_parking: GstSwitch | None = None
    gst_maintenance: GstSwitch | None = None
    gst_others: list[GstSwitch | None] = []
    locked: dict[str, int] | None = None
    cash_in_agreement: Literal["include", "ignore"] | None = None  # MC4: Standard English companies only


def _locked(flat: dict) -> bool:
    return flat.get("status") in P.LOCKED_STATUSES or bool(flat.get("booking_id"))


async def _setup(flat: dict) -> dict:
    return P.setup_of(await db.projects.find_one({"id": flat["project_id"]}, {"_id": 0, "pricing_setup": 1}))


async def _others(company_id: str, lines: list[OtherLine]) -> list[dict]:
    ids = [o.charge_type_id for o in lines]
    cts = {
        c["id"]: c
        for c in await db.charge_types.find({"id": {"$in": ids}, "company_id": company_id}, {"_id": 0}).to_list(None)
    }
    out = []
    for o in lines:
        ct = cts.get(o.charge_type_id)
        if not ct or ct.get("code") in NO_TIMING:
            raise ApiError(400, "Pick an other cost from the charge-type master", "INVALID_CHARGE_TYPE")
        out.append(
            {
                **o.model_dump(),
                "name": ct["name"],
                "code": ct["code"],
                "demand_at": ct.get("default_demand_timing") or "on_booking",
            }
        )
    return out


def _old_rate(flat: dict, area: float) -> float | None:
    """3J: the flat's pre-3J list rate (₹ per sq ft) offered as a suggestion for the Flat rate line — never applied by itself."""
    r = flat.get("rate_per_sqft")
    if not r and flat.get("price_paise") and area:
        r = round(flat["price_paise"] / 100 / area, 2)
    return r or None


def _view(flat: dict, setup: dict) -> dict:
    cost, area = flat.get("cost"), flat.get("saleable_sqft") or 0
    totals = None
    if cost:
        try:
            totals = PM.cost_totals(cost, area, setup.get("rounding"))
        except ApiError:
            totals = None
    return {
        "id": flat["id"],
        "flat_number": flat["flat_number"],
        "project_id": flat["project_id"],
        "block_id": flat["block_id"],
        "block_name": flat.get("block_name"),
        "floor": flat.get("floor"),
        "flat_type_code": flat.get("flat_type_code"),
        "saleable_sqft": flat.get("saleable_sqft"),
        "status": flat.get("status"),
        "cost": cost,
        "totals": totals,
        "rounding": setup.get("rounding") or "none",  # 3T: the screen applies the same round_rule as the save
        "ready": bool(totals and totals["flat"] > 0 and area),
        "old_rate": _old_rate(flat, area) if not (totals and totals["flat"] > 0) else None,
        "locked": _locked(flat),
        "locked_reason": LOCK_MSG if _locked(flat) else None,
        "version": flat.get("version"),
    }


def _set_fields(cost: dict, area: float, setup: dict, user: dict) -> dict:
    return PM.cost_fields(cost, area, setup.get("rounding"), user["id"], now_iso())


@router.get("")
async def list_costs(
    project_id: str,
    block_id: str | None = None,
    floor: int | None = None,
    user: dict = Depends(require("masters.flat.view")),
):
    ensure_project_access(user, project_id)
    cid = user["company_id"]
    q = {"project_id": project_id, "is_active": {"$ne": False}, **cm("flats", cid)}  # WPF
    if block_id:
        q["block_id"] = block_id
    if floor is not None:
        q["floor"] = floor
    setup = P.setup_of(
        await db.projects.find_one({"id": project_id, **cm("projects", cid)}, {"_id": 0, "pricing_setup": 1})
    )
    flats = await db.flats.find(q, {"_id": 0}).sort([("block_id", 1), ("floor", 1), ("flat_number", 1)]).to_list(2000)
    slots = await db.parking_slots.find(
        {"project_id": project_id, "is_active": True, **cm("parking_slots", cid)},
        {"_id": 0, "id": 1, "number": 1, "type": 1, "level": 1, "flat_id": 1, "status": 1},
    ).to_list(None)
    by_flat: dict[str, list] = {}
    for s in slots:
        if s.get("flat_id"):
            by_flat.setdefault(s["flat_id"], []).append(s)
    bn = {
        b["id"]: b["name"]
        async for b in db.blocks.find({"project_id": project_id, **cm("blocks", cid)}, {"_id": 0, "id": 1, "name": 1})
    }
    rows = [
        {
            **_view(f, setup),
            "block_name": f.get("block_name") or bn.get(f["block_id"]),
            "parking_slots": by_flat.get(f["id"], []),
        }
        for f in flats
    ]
    return {
        "items": rows,
        "free_parking": [s for s in slots if not s.get("flat_id") and s["status"] == "Available"],
        "cost_not_set": sum(1 for r in rows if not r["ready"]),
    }


@router.get("/{flat_id}")
async def get_cost(flat_id: str, user: dict = Depends(require_any("masters.flat.view", "sales.booking.create"))):
    flat = await get_or_404(db.flats, flat_id, "Flat", cm("flats", user["company_id"]))  # WPF
    ensure_project_access(user, flat["project_id"])
    slots = await db.parking_slots.find(
        {"flat_id": flat_id, "is_active": True}, {"_id": 0, "id": 1, "number": 1, "type": 1, "status": 1}
    ).to_list(50)
    blk = await db.blocks.find_one({"id": flat["block_id"]}, {"_id": 0, "name": 1})
    ft = await db.flat_types.find_one(
        {"id": flat.get("flat_type_id")}, {"_id": 0, "name": 1, "default_saleable_sqft": 1, "areas": 1}
    )
    return {
        **_view(flat, await _setup(flat)),
        "block_name": (blk or {}).get("name"),
        "parking_slots": slots,
        "type_saleable_sqft": await type_area_db(ft),  # 3T: Saleable area first, then the old SBU area row
        "flat_type_name": (ft or {}).get("name"),
    }


@router.put("/{flat_id}")
async def save_cost(flat_id: str, body: CostIn, request: Request, user: dict = Depends(require("masters.flat.edit"))):
    flat = await get_or_404(db.flats, flat_id, "Flat", cm("flats", user["company_id"]))  # WPF
    ensure_project_access(user, flat["project_id"])
    if _locked(flat):
        raise ApiError(409, LOCK_MSG, "STATUS_LOCKED")
    setup = await _setup(flat)
    cost = {**body.model_dump(exclude={"others", "version"}), "others": await _others(user["company_id"], body.others)}
    fields = _set_fields(cost, flat.get("saleable_sqft") or 0, setup, user)
    q = {"id": flat_id, "status": {"$nin": list(P.LOCKED_STATUSES)}, "booking_id": {"$in": [None, ""]}}
    if body.version is not None:
        q["version"] = body.version
    r = await db.flats.update_one(q, {"$set": fields, "$inc": {"version": 1}})
    if not r.matched_count:
        raise ApiError(409, "This flat changed meanwhile — reopen it", "VERSION_CONFLICT")
    await write_audit(user, "flat.cost", "flat", flat_id, before=flat.get("cost"), after=cost)
    return await get_cost(flat_id, user)


@router.post("/apply-many")
async def apply_many(body: ApplyManyIn, request: Request, user: dict = Depends(require("masters.flat.edit"))):
    flats = await db.flats.find({"id": {"$in": body.flat_ids}}, {"_id": 0}).to_list(None)
    if len(flats) != len(set(body.flat_ids)):
        raise ApiError(404, "One or more flats not found", "NOT_FOUND")
    for pid in {f["project_id"] for f in flats}:
        ensure_project_access(user, pid)
    cost = {
        **body.cost.model_dump(exclude={"others", "version"}),
        "others": await _others(user["company_id"], body.cost.others),
    }
    setups: dict[str, dict] = {}
    rows, skipped = [], []
    for f in flats:
        if _locked(f):
            skipped.append(f["flat_number"])
            continue
        setups.setdefault(f["project_id"], await _setup(f))
        area = f.get("saleable_sqft") or 0
        try:
            t = PM.cost_totals(cost, area, setups[f["project_id"]].get("rounding"))
        except ApiError:
            t = None
        rows.append(
            {"id": f["id"], "flat_number": f["flat_number"], "saleable_sqft": area, "totals": t, "ok": bool(t and area)}
        )
    n = len(skipped)
    note = f"{n} booked flat{'s' if n != 1 else ''} skipped" if n else None
    if body.confirm:
        bad = [r["flat_number"] for r in rows if not r["ok"]]
        if bad:
            raise ApiError(422, f"Add the saleable area first: {', '.join(bad[:10])}", "AREA_MISSING")
        for r in rows:
            f = next(x for x in flats if x["id"] == r["id"])
            fields = _set_fields(cost, r["saleable_sqft"], setups[f["project_id"]], user)
            await db.flats.update_one(
                {"id": r["id"], "status": {"$nin": list(P.LOCKED_STATUSES)}, "booking_id": {"$in": [None, ""]}},
                {"$set": fields, "$inc": {"version": 1}},
            )
        await write_audit(
            user,
            "flat.cost_apply_many",
            "flat",
            rows[0]["id"] if rows else "-",
            after={"flats": len(rows), "skipped": skipped, "cost": cost},
        )
    return {"items": rows, "skipped": skipped, "skipped_note": note, "applied": body.confirm, "count": len(rows)}


async def price_for(flat: dict, body: PriceIn) -> dict:
    if not flat.get("cost_ready") or not flat.get("cost"):
        raise ApiError(409, "Cost not set — set it in Masters → Flat cost & parking", "COST_NOT_SET")
    setup = await _setup(flat)
    price = PM.compute(
        flat["cost"], flat.get("saleable_sqft") or 0, body.model_dump(exclude={"locked"}), setup.get("rounding")
    )
    PM.check_locked(price, body.locked)
    return price


@router.post("/{flat_id}/price")
async def price_preview(
    flat_id: str, body: PriceIn, user: dict = Depends(require_any("sales.booking.create", "masters.flat.view"))
):
    flat = await get_or_404(db.flats, flat_id, "Flat", cm("flats", user["company_id"]))  # WPF
    ensure_project_access(user, flat["project_id"])
    return await price_for(flat, body)
