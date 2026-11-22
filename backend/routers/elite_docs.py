"""R0-C REQ-488/490: download the Elite payment document (on demand, never stored) and its series number."""

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from db import db
from deps import require
from services import doc_series
from services.elite import payment_docs as PD
from utils import ApiError

router = APIRouter(tags=["elite-docs"])


@router.get("/payments/{payment_id}/document/meta")
async def doc_meta(payment_id: str, user: dict = Depends(require("finance.payment.view"))):
    p = await db.payments.find_one({"id": payment_id, "company_id": user["company_id"]}, {"_id": 0, "id": 1})
    if not p:
        raise ApiError(404, "Payment not found", "NOT_FOUND")
    n = await doc_series.get(payment_id)
    return {"payment_id": payment_id, "series": n and n["series"], "number": n and n["number"],
            "kind": None if not n else ("P5 receipt" if n["series"] == "p5" else "Tax invoice-cum-receipt")}  # fmt: skip  # noqa: E501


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
