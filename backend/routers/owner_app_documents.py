"""BKA5b (MASTER_PLAN P13): booking documents on the owner-app API, /api/owner-app/v1/sales/documents… Thin wrappers
(BKA D1) over routers/pdfs.py and routers/docgen.py, called in-process untouched: the route's own right (the website's
require()), and the builders' own ensure_project_access, so the PDF is the website's PDF for that person (P5 ruling B).
Delivery (the OA-BK pattern): the request renders the website's PDF and answers a file link bound to this phone link +
company, valid 120 s; the file route serves it only to that link (anything else: 404, no bytes). Share wraps docgen
share exactly (the website's own 900 s link) on the writer lane (Idempotency-Key, no PIN stamp: not a money write)."""

import secrets
from datetime import UTC, datetime, timedelta

from bson import Binary
from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import Field

from db import db
from deps import ensure_project_access
from routers import docgen as DG
from routers import pdfs as PDF
from routers import waivers as WV
from routers.owner_app import reader, web_user
from routers.owner_app_booking_read import jsonable, sent
from routers.owner_app_sales import need
from routers.owner_app_writer import run, writer
from utils import ApiError, StrictModel

router = APIRouter(prefix="/owner-app/v1/sales", tags=["owner-app"])
LIFE, MAX_BYTES = timedelta(seconds=120), 5 * 1024 * 1024


async def _credit_note(i: dict, u: dict) -> Response:
    """WB-L2a, a declared deviation until WPF2b (P15): the website's credit-note PDF checks the company only; the app
    adds the waiver's project scope (404), as the other kinds' builders do."""
    w = await db.waivers.find_one({"id": i["waiver_id"], "company_id": u["company_id"]}, {"_id": 0, "project_id": 1})
    if w:
        ensure_project_access(u, w["project_id"])
    return await WV.credit_note_pdf(i["waiver_id"], user=u)


KINDS = {  # kind: (the website route's right, the ids it takes, the website handler)
    "receipt": ("finance.receipt.download", ("payment_id",), lambda i, u: PDF.receipt_pdf(i["payment_id"], 0, user=u)),
    "demand_letter": ("finance.demand.export", ("booking_id", "demand_id"),
                      lambda i, u: PDF.demand_letter_pdf(i["booking_id"], i["demand_id"], 0, user=u)),
    "statement": ("finance.ledger.export", ("booking_id",), lambda i, u: PDF.statement_pdf(i["booking_id"], 0, user=u)),
    "cost_sheet": ("sales.booking.export", ("booking_id",), lambda i, u: PDF.cost_sheet_pdf(i["booking_id"], 0, user=u)),
    "allotment": ("sales.booking.export", ("booking_id",), lambda i, u: PDF.allotment_pdf(i["booking_id"], 0, user=u)),
    "register": ("documents.document.view", ("doc_id",), lambda i, u: DG.download(i["doc_id"], 0, user=u)),
    "credit_note": ("finance.waiver.view", ("waiver_id",), lambda i, u: _credit_note(i, u)),
}  # fmt: skip


class DocumentIn(StrictModel):
    kind: str = Field(pattern="^(" + "|".join(KINDS) + ")$")
    payment_id: str | None = Field(default=None, max_length=64)
    booking_id: str | None = Field(default=None, max_length=64)
    demand_id: str | None = Field(default=None, max_length=64)
    doc_id: str | None = Field(default=None, max_length=64)
    waiver_id: str | None = Field(default=None, max_length=64)


_indexed = False


async def _index() -> None:
    global _indexed
    if not _indexed:
        await db.oa_doc_files.create_index("expires_at_dt", expireAfterSeconds=0, name="oa_doc_files_ttl")
        _indexed = True


@router.post("/documents/request")
async def request_document(body: DocumentIn, request: Request, d=Depends(reader)):
    """REQ-1590/1591: the website's PDF for this person (its 403 / 404 as is), then a 120 s file link for this phone."""
    link, wu = d[0], web_user(d[1])
    right, ids, handler = KINDS[body.kind]
    need(wu, right)
    got = {k: getattr(body, k) for k in ids}
    if None in got.values():
        raise ApiError(422, f"{body.kind} needs {', '.join(ids)}", "VALIDATION_ERROR")
    res: Response = await handler(got, wu)
    if len(res.body) > MAX_BYTES:  # never cut a document
        raise ApiError(413, "This document is larger than 5 MB — open it on the website", "TOO_LARGE",
                       {"bytes": len(res.body)})  # fmt: skip
    await _index()
    fid, now = secrets.token_urlsafe(24), datetime.now(UTC)
    await db.oa_doc_files.insert_one({"id": fid, "company_id": link["company_id"], "link_id": link["id"],
                                      "kind": body.kind, "ids": got, "bytes": Binary(res.body),
                                      "disposition": res.headers.get("content-disposition"),
                                      "created_at_dt": now, "expires_at_dt": now + LIFE})  # fmt: skip
    return {"file": f"/api/owner-app/v1/sales/documents/file/{fid}", "bytes": len(res.body),
            "expires_in_sec": int(LIFE.total_seconds())}  # fmt: skip


@router.get("/documents/file/{fid}")
async def document_file(fid: str, d=Depends(reader)):
    """REQ-1592: only the phone link + company that asked, within 120 s; anything else is 404 with no detail."""
    link = d[0]
    f = await db.oa_doc_files.find_one({"id": fid, "company_id": link["company_id"], "link_id": link["id"],
                                        "expires_at_dt": {"$gt": datetime.now(UTC)}}, {"_id": 0})  # fmt: skip
    if not f:
        raise ApiError(404, "Not found", "NOT_FOUND")
    h = {"Cache-Control": "no-store"} | ({"Content-Disposition": f["disposition"]} if f.get("disposition") else {})
    h |= {"Access-Control-Expose-Headers": "Content-Disposition"}  # REQ-1642: a browser build can read the file name
    return Response(bytes(f["bytes"]), media_type="application/pdf", headers=h)


@router.get("/documents/register")
async def document_register(project_id: str | None = None, block_id: str | None = None, type: str | None = None,
                            customer_id: str | None = None, booking_id: str | None = None,
                            sent_: str | None = Query(None, alias="sent"),
                            voided: str | None = None, q: str | None = None, date_from: str | None = None,
                            date_to: str | None = None, limit: int = 100, d=Depends(reader)):  # fmt: skip
    """REQ-1596: GET /api/docgen/register (documents.document.view) for this person, its own filters and limit."""
    wu = web_user(d[1])
    need(wu, "documents.document.view")
    res = await DG.register(project_id, block_id, type, customer_id, booking_id, sent_, voided, q, date_from, date_to,
                            limit, None, user=wu)  # fmt: skip
    return sent(jsonable(res))


@router.post("/documents/{doc_id}/share")
async def share_document(doc_id: str, request: Request, d=Depends(writer)):
    """REQ-1594/1595: POST /api/docgen/{id}/share exactly (the website's 900 s link) under the Idempotency-Key."""
    wu = web_user(d[1])

    async def call():
        need(wu, "documents.document.share")
        return await DG.share(doc_id, request, user=wu)

    return await run(request, d, call)
