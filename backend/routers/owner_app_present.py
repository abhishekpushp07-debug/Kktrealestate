"""BKA1b (MASTER_PLAN P07): Present mode + price preview for the owner app (/api/owner-app/v1/sales). Present answers are
built field by field into allow-list models (extra="forbid"): nothing is copied from a source dict (BKA D4, REQ-1487/1491).
The price/breakdown/plans routes are thin wrappers over the website handlers (BKA D1)."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict

from core.errors import ApiError
from db import db
from deps import ensure_project_access
from routers import bookings as BK
from routers import cms as CMS
from routers import construction as CN
from routers import flat_cost as FC
from routers import inventory as IV
from routers import projects as PR
from routers.blocks import get_block
from routers.owner_app import reader, web_user
from routers.owner_app_sales import need
from services import inventory as inv
from services import project_media as pm
from services import ttlcache

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])
P5_KEYS = ("p5", "total_p5", "cash_in_agreement", "agreement_base")  # price_model.compute's P5 / cash keys


class Out(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Photo(Out):
    url: str
    mime: str | None


class Media(Out):
    hero_images: list[str]
    video_urls: list[str]
    virtual_tour_urls: list[str]
    brochure_document_id: str | None
    map_embed_url: str | None


class FlatType(Out):
    name: str | None
    code: str | None
    bhk: float | None


class Position(Out):
    position: int | None
    flat_type: FlatType | None


class FloorPlan(Out):
    from_floor: int | None
    to_floor: int | None
    template_name: str | None
    positions: list[Position]


class PresentOut(Out):
    flat_number: str
    floor: int | None
    floor_label: str | None
    tower: str | None
    flat_type: str | None
    area_sqft: float | None
    facing: str | None
    is_corner: bool | None
    status: str
    list_price_paise: int | None
    photos: list[Photo]
    media: Media
    floor_plan: FloorPlan | None


class Line(Out):
    name: str | None
    code: str | None
    base: str | None
    amount_paise: int
    gst_percent: float | None
    gst_paise: int
    total_paise: int
    demand_at: str | None


class Installment(Out):
    seq: int | None
    name: str | None
    percent: float | None
    trigger_label: str | None
    due_days: int | None


class Plan(Out):
    id: str
    name: str | None
    is_default: bool
    installments: list[Installment]


class Part(Out):
    name: str
    amount_paise: int
    gst_percent: float | None
    gst_paise: int


class CostSheetOut(Out):
    model: str  # "3j-v2" (cost-ready flat: the wizard's price) | "legacy" (the wizard's legacy breakdown)
    flat_number: str
    list_price_paise: int
    agreement_value_paise: int
    agreement_gst_percent: float | None
    agreement_gst_paise: int
    charges: list[Line]
    additional_charges_total_paise: int
    gst_total_paise: int
    total_final_value_paise: int
    plan: Plan | None
    plans: list[dict[str, str | bool | None]]
    total_before_gst_paise: int | None = None  # 3j-v2 only: the wizard's Total (before GST) / GST / Total final value
    total_gst_paise: int | None = None
    total_deal_value_paise: int | None = None
    parts: list[Part] = []


async def _flat(flat_id: str, wu: dict) -> dict:
    f = await db.flats.find_one({"id": flat_id, "company_id": wu["company_id"], "is_active": True}, {"_id": 0})
    if not f:
        raise ApiError(404, "Flat not found", "NOT_FOUND")
    ensure_project_access(wu, f["project_id"])
    return f


def display_viewer(wu: dict) -> dict:
    """The person as a display-status viewer: Present never shows the real status, even to its holders (REQ-1488)."""
    return {**wu, "permissions": [p for p in wu["permissions"] if p != inv.REAL_STATUS_PERM]}


def _floor_plan(block: dict, floor) -> FloorPlan | None:
    for p in block.get("floor_plans") or []:
        if (p.get("from_floor") or 0) <= (floor or 0) <= (p.get("to_floor") or 0):
            pos = [Position(position=x.get("position"), flat_type=FlatType(**{k: (x.get("flat_type") or {}).get(k)
                            for k in ("name", "code", "bhk")}) if x.get("flat_type") else None)
                   for x in p.get("resolved_positions") or []]  # fmt: skip
            return FloorPlan(from_floor=p.get("from_floor"), to_floor=p.get("to_floor"),
                             template_name=p.get("template_name"), positions=pos)  # fmt: skip
    return None


CACHE_S = 30  # bka1b (orchestrator): the per-project and per-block parts only, behind the data stamp


async def project_media(project_id: str, wu: dict) -> tuple[list, dict]:
    """list_photos + project_website through the website handlers, shared ≤ 30 s per company + project (+ the data
    stamp, so a photo or CMS edit is seen on the next call). Rights and scope are checked before this, on every call;
    the photo signature has no expiry (project_media.media_sig), so a cached URL stays valid."""

    async def make():
        return (await PR.list_photos(project_id, wu))["photos"], (await CMS.project_website(project_id, wu))["website"]

    return await ttlcache.cached(f"oapresent:p:{wu['company_id']}:{project_id}", CACHE_S, make, local=True)


async def floor_plans(block_id: str, wu: dict) -> list:
    """get_block's resolved floor plans (its own dict: the response_model drops them), ≤ 30 s per company + block."""

    async def make():
        return (await get_block(block_id, wu)).get("floor_plans") or []

    return await ttlcache.cached(f"oapresent:b:{wu['company_id']}:{block_id}", CACHE_S, make, local=True)


@router.get("/flats/{flat_id}/present")
async def present(flat_id: str, d=Depends(reader)):
    """D4: the customer-safe projection of one flat + its project's media and the floor plan of its floor."""
    wu = web_user(d[1])
    need(wu, "masters.project.view")
    f = await _flat(flat_id, wu)
    card = await IV.flat_card(flat_id, display_viewer(wu))  # the website's display layer (Hidden → 404); never cached
    photos, web = await project_media(f["project_id"], wu)
    block = {"floor_plans": await floor_plans(f["block_id"], wu)}
    return PresentOut(
        flat_number=card["flat_number"], floor=card["floor"], floor_label=card["floor_label"], tower=card["tower"],
        flat_type=card["flat_type_code"], area_sqft=card["area"], facing=card["facing"], is_corner=card["is_corner"],
        status=card["status"], list_price_paise=f.get("price_paise"),
        photos=[Photo(url=pm.signed(p["url"], f["project_id"]), mime=p.get("mime")) for p in photos],
        media=Media(hero_images=list(web.get("hero_images") or []), video_urls=list(web.get("video_urls") or []),
                    virtual_tour_urls=list(web.get("virtual_tour_urls") or []),
                    brochure_document_id=web.get("brochure_document_id"), map_embed_url=web.get("map_embed_url")),
        floor_plan=_floor_plan(block, card["floor"]),
    ).model_dump()  # fmt: skip


class CostSheetIn(Out):
    payment_plan_id: str | None = None


def _plan(p: dict) -> Plan:
    return Plan(id=p["id"], name=p.get("name"), is_default=bool(p.get("is_default")),
                installments=[Installment(**{k: i.get(k) for k in ("seq", "name", "percent", "trigger_label", "due_days")})
                              for i in sorted(p.get("installments") or [], key=lambda i: i.get("seq") or 0)])  # fmt: skip


def _part(name: str, value: int, g: dict | None) -> Part:
    return Part(name=name, amount_paise=round(value * 100), gst_percent=(g or {}).get("percent"),
                gst_paise=round((g or {}).get("amount", 0) * 100))  # fmt: skip


async def _quote_3j(f: dict) -> dict:
    """PRS1 REQ-1710/1711: the wizard's 3j-v2 price at list price (POST /api/flat-cost/{id}/price, no discount),
    Account only (p5 = 0: P5-free). Only the allow-listed totals and parts are copied, never a P5 / cash key."""
    p = await FC.price_for(f, FC.PriceIn(p5=0))
    parts = [_part("Flat", p["flat_after_discount"], p["gst_account"]), _part("Parking", p["parking"]["value"], p["gst_parking"]),
             _part("Maintenance", p["maintenance"]["value"], p["gst_maintenance"])]  # fmt: skip
    parts += [_part(o.get("name") or "Other", o["amount"], o["gst"]) for o in p["others"]]
    tb, tg, td = (round(p[k] * 100) for k in ("total_before_gst", "total_gst", "total_deal_value"))
    return {"agreement_value_paise": tb, "agreement_gst_percent": p["gst_account"]["percent"],
            "agreement_gst_paise": round(p["gst_account"]["amount"] * 100), "charges": [], "additional_charges_total_paise": 0,
            "gst_total_paise": tg, "total_final_value_paise": td, "total_before_gst_paise": tb, "total_gst_paise": tg,
            "total_deal_value_paise": td, "parts": [x for x in parts if x.amount_paise or x.gst_paise]}  # fmt: skip


async def _quote_legacy(f: dict, plan, wu: dict) -> dict:
    """PRS1 REQ-1712: a legacy flat, as the wizard shows it: breakdown-preview at the list price."""
    b = await BK.breakdown_preview(BK.BreakdownPreviewIn(flat_id=f["id"], agreement_value=f["price_paise"] / 100,
                                                         has_plan=plan is not None), wu)  # fmt: skip
    return {k: b[k] for k in ("agreement_value_paise", "agreement_gst_percent", "agreement_gst_paise",
                              "additional_charges_total_paise", "gst_total_paise", "total_final_value_paise")} | {
        "charges": [Line(**{k: c.get(k) for k in Line.model_fields}) for c in b["charges"]]}  # fmt: skip


@router.post("/flats/{flat_id}/present/cost-sheet")
async def cost_sheet(flat_id: str, body: CostSheetIn, d=Depends(reader)):
    """D4 + PRS1: a cost-ready flat (the wizard's is3j: Flat cost set) is quoted with the wizard's 3j-v2 price at list
    price, Account only; a legacy flat with the wizard's legacy breakdown at list price. Plus the chosen applicable plan's
    schedule (else the first applicable). No P5 / cash field."""
    wu = web_user(d[1])
    need(wu, "sales.booking.create")
    f = await _flat(flat_id, wu)
    is3j = bool(f.get("cost_ready") and f.get("cost"))
    if not is3j and not f.get("price_paise"):
        raise ApiError(409, "Cost not set — set it in Masters → Flat cost & parking", "COST_NOT_SET")  # price_for's own
    plans = await CN.applicable_plans(f["project_id"], f["block_id"])
    plan = (
        next((p for p in plans if p["id"] == body.payment_plan_id), None)
        if body.payment_plan_id
        else (plans or [None])[0]
    )
    if body.payment_plan_id and not plan:
        raise ApiError(409, "Chosen payment plan is not assigned to this tower", "PLAN_NOT_APPLICABLE")
    q = await _quote_3j(f) if is3j else await _quote_legacy(f, plan, wu)
    return CostSheetOut(
        model="3j-v2" if is3j else "legacy", flat_number=f["flat_number"], list_price_paise=f.get("price_paise") or 0, **q,
        plan=_plan(plan) if plan else None,
        plans=[{"id": p["id"], "name": p.get("name"), "is_default": bool(p.get("is_default"))} for p in plans],
    ).model_dump()  # fmt: skip


@router.post("/flats/{flat_id}/price")
async def price(flat_id: str, body: FC.PriceIn, d=Depends(reader)):
    """The website's POST /api/flat-cost/{id}/price (booking wizard), as it is: booking staff see and enter the
    P5 / Account split (WP5 ruling B, 2026-12-14; BKA3c retired bka1b's Account-only branch). Present stays P5-free."""
    wu = web_user(d[1])
    need(wu, "sales.booking.create", "masters.flat.view")
    return await FC.price_preview(flat_id, body, wu)


@router.post("/bookings/breakdown-preview")
async def breakdown(body: BK.BreakdownPreviewIn, d=Depends(reader)):
    """The website's POST /api/bookings/breakdown-preview, plus the project scope (404 outside it)."""
    wu = web_user(d[1])
    need(wu, "sales.booking.create")
    await _flat(body.flat_id, wu)
    return await BK.breakdown_preview(body, wu)


@router.get("/flats/{flat_id}/plans")
async def plans(flat_id: str, d=Depends(reader)):
    """The website's GET /api/projects/{p}/blocks/{b}/payment-plans for this flat's tower (the applicable plans)."""
    wu = web_user(d[1])
    need(wu, "masters.payment_plan.view")
    f = await _flat(flat_id, wu)
    return await CN.block_payment_plans(f["project_id"], f["block_id"], wu)
