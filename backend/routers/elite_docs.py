"""R0-C REQ-488/490: download the Elite payment document (on demand, never stored) and its series number."""

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from db import db
from deps import get_current_user, require
from services import doc_series
from services.elite import payment_docs as PD
from utils import ApiError

router = APIRouter(tags=["elite-docs"])
KIND = {"p5": "P5 receipt", "invoice": "Tax invoice-cum-receipt"}


@router.get("/payments/{payment_id}/document/meta")
async def doc_meta(payment_id: str, user: dict = Depends(require("finance.payment.view"))):
    p = await db.payments.find_one({"id": payment_id, "company_id": user["company_id"]}, {"_id": 0, "id": 1})
    if not p:
        raise ApiError(404, "Payment not found", "NOT_FOUND")
    n = await doc_series.get(payment_id)
    return {"payment_id": payment_id, "series": n and n["series"], "number": n and n["number"],
            "kind": None if not n else KIND[n["series"]]}  # fmt: skip  # noqa: E501


async def elite_pdf(payment_id: str, company_id: str) -> tuple[bytes, str]:
    j = await PD.gather(payment_id, company_id)
    if not j:
        raise ApiError(404, "Payment not found", "NOT_FOUND")
    if not j["number"]:
        raise ApiError(
            409, "This receipt was posted before the new documents — use the classic receipt", "NO_DOC_NUMBER"
        )
    return PD.render(j)


@router.get("/payments/{payment_id}/document")
async def doc_pdf(payment_id: str, download: bool = False, user: dict = Depends(require("finance.receipt.download"))):
    data, name = await elite_pdf(payment_id, user["company_id"])
    disp = "attachment" if download else "inline"
    return Response(
        data,
        media_type="application/pdf",
        headers={"Content-Disposition": f'{disp}; filename="{name}"', "Cache-Control": "no-store"},
    )


@router.get("/doc-series/audit")
async def series_audit(user: dict = Depends(require("finance.payment.view"))):
    return await doc_series.audit(user["company_id"])


@router.get("/doc-series/lookup")
async def series_lookup(ids: str = "", user: dict = Depends(require("finance.payment.view"))):
    """R0 fix: which of these receipts have an Elite document (for the download button on every payment list)."""
    want = [x for x in ids.split(",") if x][:200]
    rows = await db.doc_numbers.find(
        {"company_id": user["company_id"], "payment_id": {"$in": want}},
        {"_id": 0, "payment_id": 1, "series": 1, "number": 1},
    ).to_list(None)
    return {"items": {r["payment_id"]: {"number": r["number"], "kind": KIND[r["series"]]} for r in rows}}


@router.get("/doc-series/company-check")
async def company_check(user: dict = Depends(get_current_user)):
    """R0 fix: "Complete company details for tax invoices" — GSTIN / PAN / RERA / bank details still missing."""
    co = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0}) or {}
    bank = await db.bank_accounts.find_one({"is_active": True, "account_number_enc": {"$nin": [None, ""]}}, {"_id": 1})
    return {"missing": PD.company_gaps(co, bool(bank))}
