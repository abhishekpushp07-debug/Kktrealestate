"""R0-A Family (REQ-472…475): list, search any customer, add, remove (with history + activity log)."""

import re

from fastapi import APIRouter, Depends, Query, Request
from pydantic import Field

from db import db
from deps import require
from services import family as FAM
from utils import ApiError, StrictModel, client_ip, get_or_404, now_iso, write_audit

router = APIRouter(prefix="/family", tags=["family"])


class FamilyIn(StrictModel):
    customer_id: str
    note: str | None = Field(default=None, max_length=300)


class RemoveIn(StrictModel):
    reason: str | None = Field(default=None, max_length=300)


async def _bookings(cids: list[str]) -> dict:
    out: dict = {}
    async for b in db.bookings.find(
        {"customer_id": {"$in": cids}, "status": {"$ne": "Cancelled"}},
        {"_id": 0, "id": 1, "customer_id": 1, "booking_number": 1, "project_code": 1, "flat_snapshot.flat_number": 1},
    ):
        out.setdefault(b["customer_id"], []).append(
            {
                "id": b["id"],
                "booking_number": b["booking_number"],
                "project": b.get("project_code"),
                "flat": (b.get("flat_snapshot") or {}).get("flat_number"),
            }  # fmt: skip
        )
    return out


@router.get("")
async def list_family(user: dict = Depends(require("finance.family.view"))):
    rows = await db.family_members.find({"company_id": user["company_id"], "active": True}, {"_id": 0}).to_list(2000)
    custs = {
        c["id"]: c
        async for c in db.customers.find(
            {"id": {"$in": [r["customer_id"] for r in rows]}},
            {"_id": 0, "id": 1, "full_name": 1, "phone": 1, "customer_code": 1},
        )
    }
    bks = await _bookings([r["customer_id"] for r in rows])
    items = [
        {
            **{k: r.get(k) for k in ("customer_id", "added_by_name", "added_at", "note")},
            "name": custs.get(r["customer_id"], {}).get("full_name"),
            "phone": custs.get(r["customer_id"], {}).get("phone"),
            "customer_code": custs.get(r["customer_id"], {}).get("customer_code"),
            "bookings": bks.get(r["customer_id"], []),
        }
        for r in rows
    ]
    return {"items": sorted(items, key=lambda x: (x["name"] or "", x["customer_id"])), "total": len(items)}


@router.get("/search")
async def search(q: str = Query(min_length=2, max_length=60), user: dict = Depends(require("finance.family.view"))):
    rx = {"$regex": re.escape(q.strip()), "$options": "i"}
    ids = {
        b["customer_id"]
        async for b in db.bookings.find(
            {"company_id": user["company_id"], "$or": [{"booking_number": rx}, {"flat_snapshot.flat_number": rx}]},
            {"customer_id": 1},
        ).limit(50)
    }
    q_or = [{"full_name": rx}, {"phone": rx}, {"customer_code": rx}, {"id": {"$in": list(ids)}}]
    custs = (
        await db.customers.find(
            {"company_id": user["company_id"], "$or": q_or},
            {"_id": 0, "id": 1, "full_name": 1, "phone": 1, "customer_code": 1},
        )
        .limit(25)
        .to_list(25)
    )
    fam = await FAM.family_ids(user["company_id"])
    bks = await _bookings([c["id"] for c in custs])
    return {"items": [{**c, "is_family": c["id"] in fam, "bookings": bks.get(c["id"], [])} for c in custs]}


@router.post("", status_code=201)
async def add(body: FamilyIn, request: Request, user: dict = Depends(require("finance.family.edit"))):
    c = await get_or_404(db.customers, body.customer_id, "Customer", {"company_id": user["company_id"]})
    if await FAM.is_family({"id": c["id"]}):
        raise ApiError(409, f"{c['full_name']} is already in Family", "ALREADY_FAMILY")
    ts = now_iso()
    ev = {"action": "added", "at": ts, "by": user["id"], "by_name": user["name"], "note": body.note}
    await db.family_members.update_one(
        {"company_id": user["company_id"], "customer_id": c["id"]},
        {
            "$set": {
                "active": True,
                "added_at": ts,
                "added_by": user["id"],
                "added_by_name": user["name"],
                "note": body.note,
            },
            "$push": {"history": ev},
        },
        upsert=True,
    )
    await write_audit(user, "family.add", "customer", c["id"], after={"note": body.note}, ip=client_ip(request))
    return {"customer_id": c["id"], "name": c["full_name"], "is_family": True}


@router.delete("/{customer_id}")
async def remove(
    customer_id: str,
    request: Request,
    body: RemoveIn | None = None,
    user: dict = Depends(require("finance.family.edit")),
):
    m = await db.family_members.find_one({"company_id": user["company_id"], "customer_id": customer_id, "active": True})
    if not m:
        raise ApiError(404, "Not a family member", "NOT_FOUND")
    ev = {
        "action": "removed",
        "at": now_iso(),
        "by": user["id"],
        "by_name": user["name"],
        "note": (body or RemoveIn()).reason,
    }
    await db.family_members.update_one({"_id": m["_id"]}, {"$set": {"active": False}, "$push": {"history": ev}})
    await write_audit(
        user, "family.remove", "customer", customer_id, before={"note": m.get("note")}, ip=client_ip(request)
    )
    return {"customer_id": customer_id, "is_family": False}


@router.get("/check")
async def check(
    booking_id: str | None = None, customer_id: str | None = None, user: dict = Depends(require("finance.family.view"))
):
    if booking_id:
        obj = await get_or_404(db.bookings, booking_id, "Booking", {"company_id": user["company_id"]})
    elif customer_id:
        obj = {"id": customer_id}
    else:
        raise ApiError(422, "booking_id or customer_id is required", "VALIDATION_ERROR")
    return {"is_family": await FAM.is_family(obj)}
