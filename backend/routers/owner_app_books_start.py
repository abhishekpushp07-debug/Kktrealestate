"""OABK-I1 (12.0.1): POST /owner-app/v1/books under the owner-app Idempotency-Key (REQ-1640) and GET /books, this
phone's own books (REQ-1641). Its own module: the writer lane imports routers.owner_app, so this cannot live there."""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from core.errors import ApiError
from routers import owner_app as OA
from routers import owner_app_books as BKS
from routers import owner_app_writer as WR

router = APIRouter(prefix="/owner-app/v1", tags=["owner-app"])


@router.post("/books", status_code=202)
async def book_start(request: Request, body: dict, d=Depends(OA.reader)):
    """REQ-1472/1473: starts the website's own builder for this person; one running book per phone (429 SLOW_DOWN).
    REQ-1640: under the owner-app Idempotency-Key (428 without one); a replay is the first answer and starts nothing."""
    link, user = d
    wu = OA.web_user(user)

    async def call():
        b = WR.model(OA.BookIn, body)
        code = b.kind.upper()
        spec = next((r for r in OA.book_registry() if r["id"] == code and code != "CASH-DAY"), None)
        if not spec:
            raise ApiError(404, "This book is not available", "REPORT_NOT_FOUND")
        if not BKS.may_make(wu, code):
            raise ApiError(403, "You do not have access to this book", "NOT_ALLOWED")
        fd = BKS.parse(spec, b.filters, await OA.options(wu))
        base = request.headers.get("origin") or str(request.base_url).rstrip("/")  # the website's own xlsx link base
        job = await BKS.start(code, b.format, fd, wu, link, OA.client_ip(request), base)
        return {"book_id": job["id"], "status": "building"}

    resp = await WR.run(request, d, call, 202)
    resp.headers.update(OA.NO_STORE)
    return resp


@router.get("/books")
async def book_list(d=Depends(OA.reader)):
    """REQ-1641: this phone link's own books in its company (24 h), recent first, as GET /books/{id}."""
    link, _ = d
    return JSONResponse({"books": [BKS.status(j) for j in await BKS.mine_all(link)]}, headers=OA.NO_STORE)
