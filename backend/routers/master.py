import hashlib
import json
import logging
import re
from typing import Literal, Optional

from fastapi import APIRouter, Depends, Request, Response
from pydantic import Field, create_model, field_validator, model_validator

from crypto import decrypt_field, encrypt_field, mask
from db import db
from deps import require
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
    to_csv,
    write_audit,
)

router = APIRouter(prefix="/master", tags=["master"])

Facing = Literal["N", "S", "E", "W", "NE", "NW", "SE", "SW"]


class RoomTypeIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    icon: str | None = None
    sort_order: int = 0


class AreaTypeIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    sort_order: int = 0
    hidden: bool = False  # PS: hidden from pickers (Carpet / Built-up) — rows kept


class ParkingSlotTypeIn(StrictModel):
    name: str = Field(min_length=1, max_length=40)
    code: str = Field(min_length=1, max_length=20)
    default_price: float | None = Field(default=None, ge=0)  # 3E: shown in the add-slots form, editable there
    sort_order: int = 0


class FlatTypeRoom(StrictModel):
    room_type_id: str
    label: str = Field(min_length=1, max_length=80)
    length_ft: float = Field(gt=0)
    width_ft: float = Field(gt=0)
    area_sqft: float | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def _auto_area(self):
        if self.area_sqft is None:
            self.area_sqft = round(self.length_ft * self.width_ft, 2)
        return self


class FlatTypeArea(StrictModel):
    area_type_id: str
    value_sqft: float = Field(gt=0)


class FlatTypeIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str | None = Field(default=None, max_length=30)  # 3T REQ-693: filled from the name when left empty
    bhk: float = Field(ge=0)
    facing: Facing | None = None
    description: str | None = None
    rooms: list[FlatTypeRoom] = []  # 3T REQ-695: rooms are optional details
    areas: list[FlatTypeArea] = []  # legacy area breakdown (optional) — the ERP shows one Saleable area per flat
    default_saleable_sqft: float | None = Field(
        default=None, gt=0
    )  # suggestion only: applied via "Apply type defaults"
    base_rate_per_sqft: float | None = Field(default=None, ge=0)
    base_price: float | None = Field(default=None, ge=0)
    spec_item_ids: list[str] = []

    @model_validator(mode="after")
    def _code_from_name(self):
        if not (self.code or "").strip():
            self.code = re.sub(r"[^A-Z0-9]+", "-", self.name.upper()).strip("-")[:30] or "FT"
        return self

    @field_validator("areas")
    @classmethod
    def _unique_areas(cls, v):
        ids = [a.area_type_id for a in v]
        if len(ids) != len(set(ids)):
            raise ValueError("Each area type may appear only once")
        return v


class BlockTypeIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    has_floors: bool = True


class AmenityIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    category: Literal["Lifestyle", "Sports", "Safety", "Convenience", "Green"]
    icon: str | None = None
    description: str | None = None


class Milestone(StrictModel):
    seq: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=80)
    cumulative_percent: float = Field(gt=0, le=100)


class MilestoneTemplateIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    milestones: list[Milestone] = Field(min_length=1)

    @field_validator("milestones")
    @classmethod
    def _increasing(cls, v):
        v = sorted(v, key=lambda m: m.seq)
        for i in range(1, len(v)):
            if v[i].cumulative_percent <= v[i - 1].cumulative_percent:
                raise ValueError("cumulative_percent must be strictly increasing")
        if v[-1].cumulative_percent != 100:
            raise ValueError("Last milestone must be 100%")
        return v


class ConstructionStageIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    description: str | None = Field(default=None, max_length=300)
    seq_hint: int = 0
    is_possession: bool = False
    applies_to_block_types: list[str] = []


class InstallmentIn(StrictModel):
    seq: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=80)
    percent: float = Field(gt=0, le=100)
    trigger_type: str
    trigger_days: int | None = Field(default=None, ge=0)
    trigger_stage_id: str | None = None
    trigger_date: str | None = None
    due_days: int | None = Field(default=None, ge=0)
    notes: str | None = Field(default=None, max_length=200)


class PaymentPlanIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    description: str | None = Field(default=None, max_length=300)
    plan_type: str = "CLP"
    installments: list[InstallmentIn] = Field(min_length=1)
    applies_percent_to: str = "BOTH_BUCKETS"
    grace_days: int = Field(default=0, ge=0)

    @field_validator("installments")
    @classmethod
    def _valid(cls, v):
        v = sorted(v, key=lambda i: i.seq)
        if len({i.seq for i in v}) != len(v):
            raise ValueError("installment seq must be unique")
        total = round(sum(round(i.percent, 2) for i in v), 2)
        if total != 100:
            raise ValueError(f"installment percents must sum to exactly 100.00 (got {total})")
        kinds = [i.trigger_type for i in v]
        allowed = {"ON_BOOKING", "DAYS_AFTER_BOOKING", "ON_STAGE", "ON_POSSESSION", "ON_DATE"}
        if any(k not in allowed for k in kinds):
            raise ValueError("invalid trigger_type")
        if kinds.count("ON_BOOKING") > 1 or kinds.count("ON_POSSESSION") > 1:
            raise ValueError("at most one ON_BOOKING and one ON_POSSESSION installment")
        for i in v:
            if i.trigger_type == "DAYS_AFTER_BOOKING" and i.trigger_days is None:
                raise ValueError(f"installment {i.seq}: trigger_days required")
            if i.trigger_type == "ON_STAGE" and not i.trigger_stage_id:
                raise ValueError(f"installment {i.seq}: trigger_stage_id required")
            if i.trigger_type == "ON_DATE" and not i.trigger_date:
                raise ValueError(f"installment {i.seq}: trigger_date required")
            i.percent = round(i.percent, 2)
        return v


async def _usage_stage(doc_id):
    plans = await db.payment_plans.count_documents({"is_active": True, "installments.trigger_stage_id": doc_id})
    stage_plans = await db.construction_stage_plans.count_documents({"is_active": True, "stage_ids": doc_id})
    return plans + stage_plans, "payment plan(s) / stage plan(s)"


async def _usage_plan(doc_id):
    return await db.bookings.count_documents({"status": "Active", "payment_plan_id": doc_id}), "active booking(s)"


class ChargeTypeIn(StrictModel):
    """Charge head (Phase PS): own GST %, calc type, default value and demand timing."""

    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    default_amount: float | None = Field(default=None, ge=0)
    is_taxable: bool = False
    default_gst_percent: float = Field(default=18, ge=0, le=100)
    calc_type: Literal["fixed", "per_sqft", "per_sqft_months", "percent_of_agreement"] = "fixed"
    default_value: float | None = Field(default=None, ge=0)
    default_demand_timing: str = "on_booking"  # on_booking | on_possession | stage:<stage_id> | manual
    sort_order: int = 0


class PaymentModeIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    requires_reference: bool = False


class BankAccountIn(StrictModel):
    bank_name: str = Field(min_length=1, max_length=120)
    account_name: str = Field(min_length=1, max_length=120)
    account_number: str = Field(min_length=4, max_length=34)
    ifsc: str = Field(min_length=4, max_length=20)
    branch: str | None = None
    is_default: bool = False


class DocumentTypeIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    applies_to: Literal["customer", "booking", "project"]


class FloorPlanPosition(StrictModel):
    position: int = Field(ge=1)
    flat_type_id: str
    facing: Facing | None = None
    is_corner: bool = False


class FloorPlanTemplateIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str | None = Field(default=None, max_length=30)
    flats_per_floor: int = Field(ge=1, le=50)
    positions: list[FloorPlanPosition] = Field(min_length=1)

    @model_validator(mode="after")
    def _positions(self):
        pos = sorted(p.position for p in self.positions)
        if pos != list(range(1, self.flats_per_floor + 1)):
            raise ValueError(f"positions must cover 1..{self.flats_per_floor} exactly once")
        return self


class PlcTypeIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    calc: Literal["per_sqft", "fixed", "percent"]
    description: str | None = None
    sort_order: int = 0


class SpecCategoryIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    sort_order: int = 0


class SpecItemIn(StrictModel):
    name: str = Field(min_length=1, max_length=120)
    spec_category_id: str
    description: str | None = None
    brand: str | None = None


def _partial(model):
    fields = {}
    for name, f in model.model_fields.items():
        fields[name] = (Optional[f.annotation], Field(default=None))
    fields["is_active"] = (Optional[bool], Field(default=None))
    fields["version"] = (Optional[int], Field(default=None))
    m = create_model(model.__name__.replace("In", "Update"), __base__=StrictModel, **fields)
    return m


async def _usage_room_type(doc_id):
    return await db.flat_types.count_documents({"is_active": True, "rooms.room_type_id": doc_id}), "flat type(s)"


async def _usage_area_type(doc_id):
    return await db.flat_types.count_documents({"is_active": True, "areas.area_type_id": doc_id}), "flat type(s)"


async def _usage_flat_type(doc_id):
    n = await db.flats.count_documents({"is_active": True, "flat_type_id": doc_id})
    b = await db.blocks.count_documents({"is_active": True, "position_flat_types.flat_type_id": doc_id})
    return n + b, "flat(s)/block(s)"


async def _usage_block_type(doc_id):
    return await db.blocks.count_documents({"is_active": True, "block_type_id": doc_id}), "block(s)"


async def _usage_amenity(doc_id):
    return await db.projects.count_documents({"is_active": True, "amenity_ids": doc_id}), "project(s)"


async def _usage_milestone_template(doc_id):
    p = await db.projects.count_documents({"is_active": True, "milestone_template_id": doc_id})
    b = await db.blocks.count_documents({"is_active": True, "milestone_template_id": doc_id})
    return p + b, "project(s)/block(s)"


async def _usage_none(doc_id):
    return 0, ""


async def _usage_allocation_category(doc_id):
    n = await db.flats.count_documents({"allocation_category_id": doc_id, "is_active": True})
    return n, "flat(s)"


async def _usage_hold_reason(doc_id):
    n = await db.flats.count_documents({"status": "Hold", "hold.reason_id": doc_id})
    return n, "active hold(s)"


class AllocationCategoryIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    bookable: bool = False
    colour: str | None = Field(default=None, max_length=9)
    sort_order: int = 0


class HoldReasonIn(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=30)
    sort_order: int = 0


async def _usage_floor_plan(doc_id):
    return await db.blocks.count_documents(
        {"is_active": True, "floor_plans.floor_plan_template_id": doc_id}
    ), "block(s)"


async def _usage_plc(doc_id):
    return await db.rate_cards.count_documents({"is_active": True, "plc_rules.plc_type_id": doc_id}), "rate card(s)"


async def _usage_spec_cat(doc_id):
    return await db.spec_items.count_documents({"is_active": True, "spec_category_id": doc_id}), "spec item(s)"


async def _usage_spec_item(doc_id):
    return await db.flat_types.count_documents({"is_active": True, "spec_item_ids": doc_id}), "flat type(s)"


async def _usage_charge_type(doc_id):
    n = await db.bookings.count_documents({"other_charges.charge_type_id": doc_id})
    return n, "booking(s)"


async def _usage_parking_type(doc_id):
    t = await db.parking_slot_types.find_one({"id": doc_id}, {"_id": 0, "name": 1})
    return (await db.parking_slots.count_documents({"type": t["name"]}) if t else 0), "parking slot(s)"


async def _usage_payment_mode(doc_id):
    return await db.payments.count_documents({"payment_mode_id": doc_id}), "receipt(s)"


async def _usage_bank_account(doc_id):
    n = await db.payments.count_documents({"bank_account_id": doc_id})
    r = await db.refunds.count_documents({"bank_account_id": doc_id})
    return n + r, "receipt(s) / refund(s)"


async def _usage_document_type(doc_id):
    return await db.documents.count_documents({"document_type_id": doc_id, "is_active": {"$ne": False}}), "document(s)"


LEGACY_GONE = {
    "milestone-templates": "Replaced in Phase 7 by /api/master/construction-stages and /api/master/payment-plans (+ /api/payment-plan-assignments)."
}

MASTERS = {
    "floor-plan-templates": (
        "floor_plan_templates",
        FloorPlanTemplateIn,
        ["name", "code"],
        _usage_floor_plan,
        "Floor Plan Template",
    ),
    "plc-types": ("plc_types", PlcTypeIn, ["name", "code"], _usage_plc, "PLC Type"),
    "spec-categories": ("spec_categories", SpecCategoryIn, ["name", "code"], _usage_spec_cat, "Specification Category"),
    "spec-items": ("spec_items", SpecItemIn, ["name", "brand"], _usage_spec_item, "Specification Item"),
    "room-types": ("room_types", RoomTypeIn, ["name", "code"], _usage_room_type, "Room Type"),
    "area-types": ("area_types", AreaTypeIn, ["name", "code"], _usage_area_type, "Area Type"),
    "flat-types": ("flat_types", FlatTypeIn, ["name", "code"], _usage_flat_type, "Flat Type"),
    "block-types": ("block_types", BlockTypeIn, ["name", "code"], _usage_block_type, "Block Type"),
    "amenities": ("amenities", AmenityIn, ["name", "category"], _usage_amenity, "Amenity"),
    "construction-stages": (
        "construction_stages",
        ConstructionStageIn,
        ["name", "code"],
        _usage_stage,
        "Construction Stage",
    ),
    "payment-plans": ("payment_plans", PaymentPlanIn, ["name", "code"], _usage_plan, "Payment Plan"),
    "charge-types": ("charge_types", ChargeTypeIn, ["name", "code"], _usage_charge_type, "Charge Head"),
    "parking-slot-types": (
        "parking_slot_types",
        ParkingSlotTypeIn,
        ["name", "code"],
        _usage_parking_type,
        "Parking Slot Type",
    ),
    "payment-modes": ("payment_modes", PaymentModeIn, ["name", "code"], _usage_payment_mode, "Payment Mode"),
    "bank-accounts": (
        "bank_accounts",
        BankAccountIn,
        ["bank_name", "account_name", "ifsc"],
        _usage_bank_account,
        "Bank Account",
    ),
    "document-types": ("document_types", DocumentTypeIn, ["name", "code"], _usage_document_type, "Document Type"),
    "allocation-categories": (
        "allocation_categories",
        AllocationCategoryIn,
        ["name", "code"],
        _usage_allocation_category,
        "Allocation Category",
    ),
    "hold-reasons": ("hold_reasons", HoldReasonIn, ["name", "code"], _usage_hold_reason, "Hold Reason"),
}


async def validate_flat_type_payload(data: dict):
    room_ids = list({r["room_type_id"] for r in data.get("rooms", [])})
    area_ids = list({a["area_type_id"] for a in data.get("areas", [])})
    if room_ids:
        n = await db.room_types.count_documents({"id": {"$in": room_ids}, "is_active": True})
        if n != len(room_ids):
            raise ApiError(400, "One or more room types are invalid or inactive", "INVALID_ROOM_TYPE")
    if area_ids:
        ats = await db.area_types.find(
            {"id": {"$in": area_ids}, "is_active": True}, {"_id": 0, "id": 1, "code": 1}
        ).to_list(None)
        if len(ats) != len(area_ids):
            raise ApiError(400, "One or more area types are invalid or inactive", "INVALID_AREA_TYPE")
        code_by_id = {a["id"]: a["code"] for a in ats}
        vals = {code_by_id[a["area_type_id"]]: a["value_sqft"] for a in data["areas"]}
        carpet, builtup, sbu = vals.get("CARPET"), vals.get("BUILTUP"), vals.get("SUPER_BUILTUP")
        if carpet is not None and builtup is not None and carpet > builtup:
            raise ApiError(422, f"Carpet area ({carpet}) cannot exceed built-up area ({builtup})", "AREA_HIERARCHY")
        if builtup is not None and sbu is not None and builtup > sbu:
            raise ApiError(
                422, f"Built-up area ({builtup}) cannot exceed the largest (legacy) area ({sbu})", "AREA_HIERARCHY"
            )
        if carpet is not None and sbu is not None and carpet > sbu:
            raise ApiError(
                422, f"Carpet area ({carpet}) cannot exceed the largest (legacy) area ({sbu})", "AREA_HIERARCHY"
            )
    from services.flat_generation import type_area_db

    area = await type_area_db(data)
    if not area or area <= 0:  # 3T REQ-696
        raise ApiError(422, "Enter the saleable area (sq ft)", "SALEABLE_REQUIRED", {"field": "default_saleable_sqft"})
    if data.get("spec_item_ids"):
        n = await db.spec_items.count_documents({"id": {"$in": data["spec_item_ids"]}, "is_active": True})
        if n != len(set(data["spec_item_ids"])):
            raise ApiError(400, "One or more specification items are invalid or inactive", "INVALID_SPEC_ITEM")


def _present_bank(doc: dict) -> dict:
    d = dict(doc)
    enc = d.pop("account_number_enc", None)
    d["account_number_masked"] = mask(decrypt_field(enc))
    return d


def _prepare_bank_in(data: dict) -> dict:
    if "account_number" in data and data["account_number"] is not None:
        data["account_number_enc"] = encrypt_field(data.pop("account_number"))
    else:
        data.pop("account_number", None)
    return data


MASTER_FEATURE = {
    "allocation-categories": "allocation_category",
    "hold-reasons": "hold_reason",
    "floor-plan-templates": "floor_plan",
    "plc-types": "plc",
    "construction-stages": "construction_stage",
    "payment-plans": "payment_plan",
    "charge-types": "charge_type",
    "parking-slot-types": "charge_type",
    "bank-accounts": "bank_account",
    "spec-categories": "specification",
    "spec-items": "specification",
    "room-types": "flat_type",
    "area-types": "flat_type",
    "flat-types": "flat_type",
    "block-types": "block_type",
    "amenities": "amenity",
    "payment-modes": "payment_mode",
    "document-types": "document_type",
}


async def _ensure_unique(
    coll, label: str, has_code: bool, company_id: str, data: dict, exclude_id: str | None = None
) -> None:
    ors = [{"name": data["name"]}] if data.get("name") else []
    if has_code and data.get("code"):
        ors.append({"code": data["code"]})
    if not ors:
        return
    q = {"company_id": company_id, "$or": ors}
    if exclude_id:
        q["id"] = {"$ne": exclude_id}
    if await coll.find_one(q):
        raise ApiError(409, f"{label} with the same name or code already exists", "DUPLICATE")


def _stamp_active(changes: dict) -> None:
    changes["updated_at"] = now_iso()
    if changes.get("is_active") is False:
        changes["deleted_at"] = now_iso()
    elif changes.get("is_active") is True:
        changes["deleted_at"] = None


async def _validate_flat_type_update(InModel, before: dict, changes: dict) -> None:
    merged = {**before, **changes}
    if "rooms" in changes or "areas" in changes:
        InModel.model_validate({k: merged[k] for k in InModel.model_fields if k in merged})
    await validate_flat_type_payload(merged)


async def _annotate_usage(items: list[dict], usage_fn) -> None:
    for d in items:
        try:
            cnt, lbl = await usage_fn(d["id"])
            d["usage_count"], d["usage_label"] = cnt, lbl
        except Exception:
            logging.getLogger(__name__).debug("handled error", exc_info=True)
            d["usage_count"] = None


def _list_response(res: dict, request: Request, response: Response, coll_name: str):
    """CSV export or ETag/304 handling for a paginated master list."""
    if res.pop("_csv", False):
        return Response(
            to_csv(res["items"]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={coll_name}.csv"},
        )
    etag = '"' + hashlib.sha256(json.dumps(res, sort_keys=True, default=str).encode()).hexdigest() + '"'
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers={"ETag": etag, "Cache-Control": "private, max-age=60"})
    response.headers["ETag"] = etag
    response.headers["Cache-Control"] = "private, max-age=60"
    return res


async def _annotate_type_area(items: list[dict]):
    """3T: the flat-type list shows each type's saleable area (Saleable area, else the old SBU area row)."""
    from services.flat_generation import sbu_area_ids, type_area

    sbu = await sbu_area_ids()
    for d in items:
        d["saleable_sqft"] = type_area(d, sbu)


def _register(kind: str, coll_name: str, InModel, search_fields: list[str], usage_fn, label: str):
    feat = MASTER_FEATURE[kind]
    P_VIEW, P_CREATE, P_EDIT, P_DELETE = (f"masters.{feat}.{a}" for a in ("view", "create", "edit", "delete"))
    UpdateModel = _partial(InModel)
    coll = db[coll_name]
    is_bank = coll_name == "bank_accounts"
    is_flat_type = coll_name == "flat_types"
    has_code = "code" in InModel.model_fields

    def present(doc):
        return _present_bank(doc) if is_bank else doc

    async def _dup_check(company_id: str, data: dict, exclude_id: str | None = None):
        await _ensure_unique(coll, label, has_code, company_id, data, exclude_id)

    async def list_items(
        request: Request,
        response: Response,
        params: ListParams = Depends(),
        include_usage: bool = False,
        user: dict = Depends(require(P_VIEW)),
    ):
        q = {"company_id": user["company_id"], **search_filter(params.search, search_fields)}
        if not params.include_inactive:
            q["is_active"] = True
        sort = params.sort_spec(search_fields + ["sort_order", "created_at", "updated_at"], search_fields[0])
        if "sort_order" in InModel.model_fields and params.sort == "name":
            sort = [("sort_order", 1), ("name", 1)]
        res = await paginate(coll, q, params, sort)
        res["items"] = [present(d) for d in res["items"]]
        if include_usage and usage_fn:
            await _annotate_usage(res["items"], usage_fn)
        if is_flat_type:
            await _annotate_type_area(res["items"])
        return _list_response(res, request, response, coll_name)

    async def create_item(body: InModel, request: Request, user: dict = Depends(require(P_CREATE))):
        data = body.model_dump()
        if has_code:
            data["code"] = data["code"].upper()
        await _dup_check(user["company_id"], data)
        if is_flat_type:
            await validate_flat_type_payload(data)
        if is_bank:
            data = _prepare_bank_in(data)
            if data.get("is_default"):
                await coll.update_many({"company_id": user["company_id"]}, {"$set": {"is_default": False}})
        doc = {**base_doc(user, user["company_id"]), **data}
        await coll.insert_one(doc)
        doc.pop("_id", None)
        out = present(doc)
        await write_audit(user, f"{coll_name}.create", coll_name, doc["id"], after=out, ip=client_ip(request))
        return out

    async def get_item(item_id: str, user: dict = Depends(require(P_VIEW))):
        return present(await get_or_404(coll, item_id, label, {"company_id": user["company_id"]}))

    async def update_item(item_id: str, body: UpdateModel, request: Request, user: dict = Depends(require(P_EDIT))):
        before = await get_or_404(coll, item_id, label, {"company_id": user["company_id"]})
        changes = body.model_dump(exclude_unset=True)
        if not changes:
            raise ApiError(400, "No changes supplied", "NO_CHANGES")
        if changes.get("is_active") is False:
            await _deactivate_check(item_id)
        if has_code and changes.get("code"):
            changes["code"] = changes["code"].upper()
        await _dup_check(user["company_id"], changes, exclude_id=item_id)
        if is_flat_type:
            await _validate_flat_type_update(InModel, before, changes)
        if is_bank:
            changes = _prepare_bank_in(changes)
            if changes.get("is_default"):
                await coll.update_many(
                    {"company_id": user["company_id"], "id": {"$ne": item_id}}, {"$set": {"is_default": False}}
                )
        _stamp_active(changes)
        after = await apply_update(coll, before, changes, expected_version(request, changes.get("version")), label)
        await write_audit(
            user,
            f"{coll_name}.update",
            coll_name,
            item_id,
            before=present(before),
            after=present(after),
            ip=client_ip(request),
        )
        return present(after)

    async def _deactivate_check(item_id: str):
        count, what = await usage_fn(item_id)
        if count:
            raise ApiError(409, f"Cannot deactivate: this {label.lower()} is used by {count} active {what}", "IN_USE")

    async def deactivate_item(item_id: str, request: Request, user: dict = Depends(require(P_DELETE))):
        before = await get_or_404(coll, item_id, label, {"company_id": user["company_id"]})
        await _deactivate_check(item_id)
        await coll.update_one(
            {"id": item_id},
            {"$set": {"is_active": False, "deleted_at": now_iso(), "updated_at": now_iso()}, "$inc": {"version": 1}},
        )
        after = await coll.find_one({"id": item_id}, {"_id": 0})
        await write_audit(
            user,
            f"{coll_name}.deactivate",
            coll_name,
            item_id,
            before=present(before),
            after=present(after),
            ip=client_ip(request),
        )
        return present(after)

    async def activate_item(item_id: str, request: Request, user: dict = Depends(require(P_EDIT))):
        before = await get_or_404(coll, item_id, label, {"company_id": user["company_id"]})
        await coll.update_one(
            {"id": item_id},
            {"$set": {"is_active": True, "deleted_at": None, "updated_at": now_iso()}, "$inc": {"version": 1}},
        )
        after = await coll.find_one({"id": item_id}, {"_id": 0})
        await write_audit(
            user,
            f"{coll_name}.restore",
            coll_name,
            item_id,
            before=present(before),
            after=present(after),
            ip=client_ip(request),
        )
        return present(after)

    tag = f"master:{kind}"
    router.add_api_route(f"/{kind}", list_items, methods=["GET"], name=f"list_{coll_name}", tags=[tag])
    router.add_api_route(
        f"/{kind}", create_item, methods=["POST"], status_code=201, name=f"create_{coll_name}", tags=[tag]
    )
    router.add_api_route(f"/{kind}/{{item_id}}", get_item, methods=["GET"], name=f"get_{coll_name}", tags=[tag])
    router.add_api_route(f"/{kind}/{{item_id}}", update_item, methods=["PATCH"], name=f"update_{coll_name}", tags=[tag])
    router.add_api_route(
        f"/{kind}/{{item_id}}/deactivate", deactivate_item, methods=["POST"], name=f"deactivate_{coll_name}", tags=[tag]
    )
    router.add_api_route(
        f"/{kind}/{{item_id}}/activate", activate_item, methods=["POST"], name=f"activate_{coll_name}", tags=[tag]
    )
    router.add_api_route(
        f"/{kind}/{{item_id}}/restore", activate_item, methods=["POST"], name=f"restore_{coll_name}", tags=[tag]
    )


@router.api_route("/milestone-templates", methods=["GET", "POST"], include_in_schema=False)
@router.api_route(
    "/milestone-templates/{rest:path}", methods=["GET", "POST", "PATCH", "DELETE"], include_in_schema=False
)
async def legacy_milestone_templates(rest: str = "", user: dict = Depends(require("masters.construction_stage.view"))):
    raise ApiError(410, LEGACY_GONE["milestone-templates"], "LEGACY_GONE")


for _kind, (_coll, _model, _fields, _usage, _label) in MASTERS.items():
    _register(_kind, _coll, _model, _fields, _usage, _label)
