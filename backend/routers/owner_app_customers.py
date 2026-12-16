"""BKA3a (MASTER_PLAN P08): customers on the owner-app API, /api/owner-app/v1/sales/customers. Thin wrappers (BKA D1):
the website handler itself, in-process, with web_user → the same answer. Reads on the reader lane; writes on the writer
lane (owner_app_writer: fresh rights, lock, 30/min, Idempotency-Key). KYC files: both website upload paths, chosen as
the website chooses (media.sign answers mode "server" when Supabase is not routed → init / parts / complete)."""

from fastapi import APIRouter, Depends, Header, Query, Request
from pydantic import Field

from core.errors import ApiError
from db import db
from models_out import CustomersOut, CustomersOutPage
from routers import customers as CU
from routers import files as FI
from routers import media as ME
from routers.owner_app import reader, web_user
from routers.owner_app_sales import as_website, list_params, need
from routers.owner_app_writer import model, run, writer
from services import kyc_files as kyc
from utils import StrictModel

router = APIRouter(prefix="/owner-app/v1/sales/customers", tags=["owner-app"])


@router.get("")
async def search(q: str | None = Query(None, max_length=100), page: int = Query(1, ge=1),
                 page_size: int = Query(20, ge=1, le=200), d=Depends(reader)):  # fmt: skip
    """GET /api/customers?search=q for this person (the website's order: newest first)."""
    wu = web_user(d[1])
    need(wu, "sales.customer.view")
    p = list_params(page, page_size)
    p.search = q
    return as_website(CustomersOutPage, await CU.list_customers(p, user=wu))


@router.get("/check-duplicate")
async def check_duplicate(phone: str | None = None, pan: str | None = None, exclude_id: str | None = None,
                          d=Depends(reader)):  # fmt: skip
    """GET /api/customers/check-duplicate for this person (REQ-222: phone or PAN already on a profile)."""
    wu = web_user(d[1])
    need(wu, "sales.customer.view")
    return await CU.check_duplicate(phone, pan, exclude_id, wu)


@router.get("/{customer_id}")
async def get_one(customer_id: str, request: Request, d=Depends(reader)):
    """GET /api/customers/{id} for this person, masked (never revealed on the phone)."""
    wu = web_user(d[1])
    need(wu, "sales.customer.view")
    return as_website(CustomersOut, await CU.get_customer(customer_id, request, False, wu))


@router.post("", status_code=201)
async def create(request: Request, body: dict, d=Depends(writer)):
    """POST /api/customers (sales.customer.create, CustomerIn): the same customer, the next gap-free number."""
    wu = web_user(d[1])

    async def call():
        need(wu, "sales.customer.create")
        return await CU.create_customer(model(CU.CustomerIn, body), request, wu)

    return await run(request, d, call, 201)


@router.patch("/{customer_id}")
async def edit(customer_id: str, request: Request, body: dict, d=Depends(writer)):
    """PATCH /api/customers/{id} (sales.customer.edit, CustomerUpdate, the same version / If-Match rule)."""
    wu = web_user(d[1])

    async def call():
        need(wu, "sales.customer.edit")
        return await CU.update_customer(customer_id, model(CU.CustomerUpdate, body), request, wu)

    return await run(request, d, call)


class KycFileIn(StrictModel):
    co_applicant_id: str = Field(min_length=1, max_length=64)
    kind: str = Field(pattern="^(kyc_pan|kyc_aadhaar|kyc_other)$")
    filename: str = Field(min_length=1, max_length=200)
    size: int
    sha256: str | None = Field(default=None, max_length=64)


async def _kyc_body(customer_id: str, body: dict, wu: dict) -> dict:
    """The website's upload body for a co-applicant KYC file; the co-applicant must be this customer's."""
    b = model(KycFileIn, body)
    out = {"filename": b.filename, "size": b.size, "kind": b.kind, "entity_type": "co_applicant",
           "entity_id": b.co_applicant_id, "customer_id": customer_id} | ({"sha256": b.sha256} if b.sha256 else {})  # fmt: skip
    FI.check_init(out, wu)  # the website's rights / size / type rules first, word for word
    c = await db.customers.find_one(
        {"id": customer_id, "company_id": wu["company_id"]}, {"_id": 0, "co_applicants.id": 1}
    )
    if not c:
        raise ApiError(404, "Customer not found", "NOT_FOUND")
    if b.co_applicant_id not in {x.get("id") for x in c.get("co_applicants") or []}:
        raise ApiError(422, "Not a co-applicant of this customer", "VALIDATION_ERROR")
    return out


async def _upload(coll, upload_id: str, customer_id: str, wu: dict, missing: str) -> None:
    """Only this person's own KYC upload for this customer (otherwise the website's own not-found answer)."""
    q = {"id": upload_id, "user_id": wu["id"], "customer_id": customer_id, "kind": {"$in": list(kyc.KYC_KINDS)}}
    if not await coll.find_one(q, {"_id": 1}):
        raise ApiError(404, missing, "NOT_FOUND")


@router.post("/{customer_id}/kyc/upload-url", status_code=201)
async def kyc_upload_url(customer_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/media/uploads/sign for a co-applicant's KYC file: a signed upload URL (TUS over 6 MB), or
    {"mode": "server"} when the website would use its server path (then POST …/kyc/uploads)."""
    wu = web_user(d[1])

    async def call():
        return await ME.sign(await _kyc_body(customer_id, body, wu), request, wu)

    return await run(request, d, call, 201)


@router.post("/{customer_id}/kyc/uploads/{upload_id}/confirm", status_code=201)
async def kyc_confirm(customer_id: str, upload_id: str, request: Request, d=Depends(writer)):
    """POST /api/media/uploads/{id}/confirm: the file is checked and attached to the co-applicant (kyc.upload)."""
    wu = web_user(d[1])

    async def call():
        await _upload(db.media_uploads, upload_id, customer_id, wu, "Upload not found or already confirmed")
        return await ME.confirm(upload_id, request, wu)

    return await run(request, d, call, 201)


@router.post("/{customer_id}/kyc/uploads", status_code=201)
async def kyc_init(customer_id: str, request: Request, body: dict, d=Depends(writer)):
    """POST /api/uploads/init (the website's server path) for a co-applicant's KYC file: 5 MB parts."""
    wu = web_user(d[1])

    async def call():
        return await FI.upload_init(await _kyc_body(customer_id, body, wu), request, wu)

    return await run(request, d, call, 201)


@router.put("/{customer_id}/kyc/uploads/{upload_id}/parts/{n}")
async def kyc_part(customer_id: str, upload_id: str, n: int, request: Request, x_part_sha256: str = Header(...),
                   d=Depends(writer)):  # fmt: skip
    """PUT /api/uploads/{id}/parts/{n}: the raw bytes of one part, X-Part-Sha256 = its sha256."""
    wu = web_user(d[1])

    async def call():
        await _upload(db.uploads, upload_id, customer_id, wu, "Upload not found or already completed")
        return await FI.upload_part(upload_id, n, request, x_part_sha256, wu)

    return await run(request, d, call)


@router.post("/{customer_id}/kyc/uploads/{upload_id}/complete", status_code=201)
async def kyc_complete(customer_id: str, upload_id: str, request: Request, d=Depends(writer)):
    """POST /api/uploads/{id}/complete: the parts are joined, checked and attached to the co-applicant."""
    wu = web_user(d[1])

    async def call():
        await _upload(db.uploads, upload_id, customer_id, wu, "Upload not found or already completed")
        return await FI.upload_complete(upload_id, request, wu)

    return await run(request, d, call, 201)
