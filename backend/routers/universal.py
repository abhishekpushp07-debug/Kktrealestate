"""R1 Universal reports: builder sections on screen, the four everyday reports, PDF book / Excel jobs, saved views."""

import asyncio
import hashlib
import json
import time
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from core import company_scope as cs
from db import db
from deps import require_any
from report_codes import UNIVERSAL
from reports_powerful import export_pool
from reports_powerful.base import P5_PERM, sees_p5
from reports_universal import book as BK
from reports_universal import engine as E
from reports_universal import views as V
from reports_v3.registry import REGISTRY
from services import clock
from services import emergency_lock as EL
from utils import ApiError, client_ip, now_iso, write_audit

router = APIRouter(prefix="/universal", tags=["universal"])
PERM = REGISTRY["customer-status"]["permission"]


def _with_p5(guard):
    """UB5 (REQ-1389): the book always holds the P5 chapters, so it also needs the P5 report right."""
    codes = (*guard.perm_codes, P5_PERM)

    async def dep(user: dict = Depends(guard)) -> dict:
        if not sees_p5(user):
            raise ApiError(
                403,
                f"Missing permission: {codes[-1]}",
                "PERMISSION_DENIED",
                {"missing": codes[-1], "any_of": [codes[-1]]},
            )
        return user

    dep.perm_code, dep.perm_codes = guard.perm_code, list(codes)
    return dep


UNI = _with_p5(require_any(PERM, UNIVERSAL))  # B1b: the own code OR today's shared code (services.report_access) + UB5


BOOT = uuid.uuid4().hex  # a job "running" under another boot was cut by a restart → "Build stopped — try again"
MAX_BUILDS, CHUNK = 3, 4 * 1024 * 1024
_ix = False


class Sel(BaseModel):
    filters: dict = Field(default_factory=dict)
    sections: list[str] = Field(default_factory=list)
    preset: str | None = None
    format: str = "pdf"


class DrillIn(BaseModel):
    filters: dict = Field(default_factory=dict)
    kpi: str


BOOK_LINK_TTL_S = 600


def _book_link(book_id: str, company_id: str) -> str:
    from routers.files import _sign

    exp = int(time.time()) + BOOK_LINK_TTL_S
    return (
        f"/api/universal/books/{book_id}/dl?exp={exp}&c={company_id}&sig={_sign(f'book:{company_id}:{book_id}', exp)}"
    )


class ViewIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    filters: dict = Field(default_factory=dict)
    sections: list[str] = Field(default_factory=list)
    preset: str | None = None  # R1-b: a view saved from a preset restores that preset (and its report code)


def _code(preset: str | None) -> str:
    return f"R1-{(preset or 'UNI').upper()[:4]}"


async def book_meta(user: dict, title: str, preset: str | None, filters: dict, b: dict, ds: dict) -> dict:
    """R1-V V6: cover carries the full company name, its logo (company settings) and the address line."""
    from services.pdf import company_for_pdf

    co = await company_for_pdf(
        user["company_id"], {"_id": 0, "name": 1, "legal_name": 1, "address": 1, "logo_file_id": 1}
    )
    a = co.get("address") or {}
    addr = ", ".join(str(a[k]) for k in ("line1", "line2", "city", "state", "pincode") if a.get(k))
    return {"title": title, "company": co.get("name", ""), "legal_name": co.get("legal_name") or co.get("name", ""),
            "address": addr, "logo": co.get("_logo_bytes"), "scope": b["scope"], "as_of": b["as_of"],
            "code": _code(preset), "verify": BK.verify_code(filters, ds["stamp"])}  # fmt: skip


def _keys(sel: Sel) -> list[str]:
    ks = E.PRESETS[sel.preset][1] if sel.preset in E.PRESETS else sel.sections
    return [k for k, _ in E.SECTIONS if k in ks] or [k for k, _ in E.SECTIONS]


async def _indexes():
    global _ix
    if not _ix:
        await db.report_books.create_index("created_at_dt", expireAfterSeconds=24 * 3600)
        await db.report_book_chunks.create_index("created_at_dt", expireAfterSeconds=24 * 3600)
        await db.report_book_chunks.create_index([("book_id", 1), ("n", 1)])
        _ix = True


@router.get("/meta")
async def meta(user: dict = Depends(UNI)):
    cid = user["company_id"]
    pick = {"_id": 0, "id": 1, "name": 1}
    return {
        "sections": [{"key": k, "label": l} for k, l in E.SECTIONS],
        "presets": {k: {"title": t, "sections": s} for k, (t, s) in E.PRESETS.items()},
        "reports": [{"key": k, "title": f.__name__.replace("_", " ").capitalize()} for k, f in V.REPORTS.items()],
        "not_offered": E.NOT_OFFERED,
        "options": {
            "projects": await db.projects.find({"company_id": cid}, pick)
            .sort([("name", 1), ("id", 1)])
            .to_list(None),  # ORD5: by name, id
            "towers": await db.blocks.find({"company_id": cid}, pick | {"project_id": 1})
            .sort([("name", 1), ("id", 1)])
            .to_list(None),
            "sales": await db.users.find({"company_id": cid, "is_active": True}, {"_id": 0, "id": 1, "name": 1})
            .sort([("name", 1), ("id", 1)])
            .to_list(None),
            "plans": await db.payment_plans.find({"company_id": cid}, pick)
            .sort([("name", 1), ("id", 1)])
            .to_list(None),
            "methods": sorted(set(E.METHOD.values())),
            "customer_type": ["Regular", "Family"],
            "flat_types": sorted(
                {E.flat_type(t) for t in await db.flats.distinct("flat_type_code", {"company_id": cid}) if t}
            ),
        },
    }


@router.post("/run")
async def run(sel: Sel, user: dict = Depends(UNI)):
    t0 = time.perf_counter()
    keys = _keys(sel)
    ds = await E.dataset(user, sel.filters)
    out = V.build(sel.filters, ds, keys, await E.compare_dataset(user, sel.filters, ds) if "exec" in keys else None)
    n = len(out["sections"].get("customers", {}).get("regular", [])) + len(
        out["sections"].get("customers", {}).get("family", [])
    )
    out["estimate"] = {"pages": 3 + 2 * len(keys) + n, "seconds": max(2, round(n / 40))}
    out["code"] = _code(sel.preset)
    out["ms"] = round((time.perf_counter() - t0) * 1000)
    return out


@router.post("/drill")
async def drill(body: DrillIn, user: dict = Depends(UNI)):
    """REQ: every money KPI card opens the rows behind it; the rows add up to the card."""
    E.set_scale(body.filters)
    out = V.drill(body.kpi, body.filters, await E.dataset(user, body.filters))
    if out is None:
        raise ApiError(404, "No rows behind this figure", "NOT_FOUND")
    return out


@router.post("/reports/{key}")
async def report(key: str, sel: Sel, user: dict = Depends(UNI)):
    if key not in V.REPORTS:
        raise ApiError(404, "Report not found", "NOT_FOUND")
    t0 = time.perf_counter()
    E.set_scale(sel.filters)
    if key == "method-analysis":
        f = E.fy_period(sel.filters)
        ds = await E.dataset(user, f)
        out = V.method_analysis(f, ds, await E.cheque_status(user, f, ds), await E.cancelled_pays(user, f, ds))
    else:
        out = V.REPORTS[key](sel.filters, await E.dataset(user, sel.filters))
    return out | {"ms": round((time.perf_counter() - t0) * 1000)}


@router.get("/hub-figures")
async def hub_figures(user: dict = Depends(UNI)):
    """R1: each hub tile's figure comes from the same engine call as the KPI inside the report it opens."""
    ds = await E.dataset(user, {})
    b = V.build({}, ds, ["exec", "inventory", "money", "customers"])
    S = b["sections"]
    k = {x["key"]: x for x in S["exec"]["kpis"]}
    dues = V.REPORTS["dues-list"]({}, ds)
    ma = await report("method-analysis", Sel(), user)

    def fig(v, label):
        return {"amount_paise": v, "label": label}

    return {
        "as_of": b["as_of"],
        "finance": fig(k["received"]["value"], k["received"]["label"]),
        "inventory": fig(S["inventory"]["unsold_value"], "Unsold stock at list price"),
        "project": fig(k["total_deal_value"]["value"], k["total_deal_value"]["label"]),
        "company": fig(k["total_due"]["value"], k["total_due"]["label"]),
        "customer": fig(S["customers"]["lines"]["All"]["total_due"], k["total_due"]["label"]),
        "company-summary": fig(S["money"]["total"], "Money from all sources"),
        "tower-complete": fig(k["total_due"]["value"], k["total_due"]["label"]),
        "dues-list": fig(dues["total"], k["total_due"]["label"]),
        "method-analysis": fig(ma["total"], "Σ methods · this FY"),
    }


DISK_MIN = 1.5 * 1024**3  # a book build never takes /app below 1.5 GB free


def _disk_ok() -> bool:
    import shutil

    return shutil.disk_usage("/app").free >= DISK_MIN


@router.post("/books", status_code=202)
async def start_book(sel: Sel, request: Request, user: dict = Depends(UNI)):
    await _indexes()
    if not _disk_ok():
        raise ApiError(507, "Not enough disk space to build a book — try again later", "DISK_LOW")
    cid, keys = user["company_id"], _keys(sel)
    if sel.format not in ("pdf", "xlsx"):
        raise ApiError(422, "Format must be pdf or xlsx", "VALIDATION_ERROR")
    stamp = await E._stamp(cid)
    key = hashlib.sha256(json.dumps([sel.filters, keys, sel.format, stamp], sort_keys=True).encode()).hexdigest()
    if hit := await db.report_books.find_one({"company_id": cid, "key": key, "status": "done"}, {"_id": 0}):
        return hit  # same selection + same data → same bytes, no rebuild
    running = await db.report_books.count_documents({"company_id": cid, "status": "running", "boot": BOOT})
    if running >= MAX_BUILDS:
        raise ApiError(429, "Three books are already building — try again in a minute", "BOOKS_BUSY")
    title = E.PRESETS[sel.preset][0] if sel.preset in E.PRESETS else "Universal report"
    job = {"id": str(uuid.uuid4()), "company_id": cid, "key": key, "status": "running", "progress": 0, "boot": BOOT,
           "title": title, "format": sel.format, "sections": keys, "filters": sel.filters, "stamp": stamp,
           "created_at": now_iso(), "created_at_dt": datetime.now(UTC), "by": user["id"]}  # fmt: skip
    await db.report_books.insert_one(dict(job))
    job.pop("created_at_dt")
    # a build is a read: no audit row (an audit write would move the data stamp and defeat "same data → same bytes")
    asyncio.create_task(
        _build(job, user, sel, keys, request.headers.get("origin") or str(request.base_url).rstrip("/"))
    )
    return job


async def _build(job, user, sel, keys, base_url):
    jid = job["id"]
    loop = asyncio.get_running_loop()
    try:
        t0 = time.perf_counter()
        ds = await E.dataset(user, sel.filters)
        b = V.build(sel.filters, ds, keys, await E.compare_dataset(user, sel.filters, ds) if "exec" in keys else None)
        meta = await book_meta(user, job["title"], sel.preset, sel.filters, b, ds)
        if "customers" in keys and sel.format == "pdf":
            b["detail"] = await E.customer_detail(ds)

        def prog(i, n):
            loop.call_soon_threadsafe(
                asyncio.ensure_future,
                db.report_books.update_one(
                    {"id": jid}, {"$set": {"progress": min(95, 20 + round(70 * i / max(n, 1)))}}
                ),
            )

        if sel.format == "pdf":  # BW1: rendered in the shared export worker, off the API's loop and GIL
            data, done_meta = await export_pool.run_ctx(export_pool.uni_pdf, b, keys, meta, progress=prog)
            meta.update(done_meta)
        else:
            data = await export_pool.run_ctx(BK.xlsx, b, base_url, keys)
        if not _disk_ok():
            raise RuntimeError("DISK_LOW: /app below 1.5 GB free")
        for n, i in enumerate(range(0, len(data), CHUNK)):
            await db.report_book_chunks.insert_one(
                {"book_id": jid, "n": n, "data": data[i : i + CHUNK], "created_at_dt": datetime.now(UTC)}
            )
        await db.report_books.update_one({"id": jid}, {"$set": {"status": "done", "progress": 100, "bytes": len(data), "pages": meta.get("pages"),
                                                                "seconds": round(time.perf_counter() - t0, 1)}})  # fmt: skip
    except Exception as e:  # noqa: BLE001 — any failure ends as "stopped", never a partial file
        await db.report_book_chunks.delete_many({"book_id": jid})
        await db.report_books.update_one({"id": jid}, {"$set": {"status": "stopped", "error": str(e)[:200]}})


@router.get("/books/{book_id}")
async def book_status(book_id: str, user: dict = Depends(UNI)):
    j = await db.report_books.find_one(
        {"id": book_id, "company_id": user["company_id"]}, {"_id": 0, "created_at_dt": 0}
    )
    if not j:
        raise ApiError(404, "Book not found", "NOT_FOUND")
    if j["status"] == "running" and j.get("boot") != BOOT:
        await db.report_books.update_one({"id": book_id}, {"$set": {"status": "stopped"}})
        await db.report_book_chunks.delete_many({"book_id": book_id})
        j["status"] = "stopped"
    if j["status"] == "stopped":
        j["message"] = "Build stopped — try again"
    if j["status"] == "done":
        j["download_url"] = _book_link(
            book_id, user["company_id"]
        )  # signed 10 min: a browser <a> carries no Bearer token
    return j


@router.get("/books/{book_id}/file")
async def book_file(book_id: str, user: dict = Depends(UNI)):
    j = await book_status(book_id, user)
    return await _file(j)


@router.get("/books/{book_id}/dl")
async def book_download(book_id: str, exp: int = 0, sig: str = "", c: str = ""):
    """Signed (10 min) download of a finished book, for the browser link."""
    import hmac

    from routers.files import _sign

    if not exp or exp < time.time() or not hmac.compare_digest(sig, _sign(f"book:{c}:{book_id}", exp)):
        raise ApiError(403, "Link expired or invalid; build or open the book again", "FILE_LINK_INVALID")
    # MC3-r1: a no-user signed link runs as the company its signature binds (never the home default)
    EL.gone(c)  # EL1 REQ-1376: a locked company's signed link answers as not found
    cs.set_company(c or None)
    j = await db.report_books.find_one({"id": book_id, "company_id": c}, {"_id": 0, "created_at_dt": 0})
    if not j:
        raise ApiError(404, "Book not found", "NOT_FOUND")
    return await _file(j)


async def _file(j: dict) -> Response:
    book_id = j["id"]
    if j["status"] != "done":
        raise ApiError(409, "The book is not ready", "NOT_READY")
    data = b"".join([c["data"] async for c in db.report_book_chunks.find({"book_id": book_id}).sort("n", 1)])
    ext, mt = (
        ("pdf", "application/pdf")
        if j["format"] == "pdf"
        else ("xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    )
    name = f"{j['title'].replace(' ', '-')}-{clock.day_of(j['created_at'])}.{ext}"
    return Response(data, media_type=mt, headers={"Content-Disposition": f'attachment; filename="{name}"'})


@router.get("/views")
async def views(user: dict = Depends(UNI)):
    return {
        "items": await db.report_views.find({"company_id": user["company_id"], "user_id": user["id"]}, {"_id": 0})
        .sort("name", 1)
        .to_list(200)
    }


@router.post("/views", status_code=201)
async def save_view(body: ViewIn, request: Request, user: dict = Depends(UNI)):
    v = {
        "id": str(uuid.uuid4()),
        "company_id": user["company_id"],
        "user_id": user["id"],
        **body.model_dump(),
        "preset": body.preset if body.preset in E.PRESETS else None,
        "code": _code(body.preset if body.preset in E.PRESETS else None),
        "created_at": now_iso(),
    }
    await db.report_views.insert_one(dict(v))
    await write_audit(
        user, "universal.view.save", "report_view", v["id"], after={"name": body.name}, ip=client_ip(request)
    )
    return v


@router.delete("/views/{view_id}")
async def delete_view(view_id: str, request: Request, user: dict = Depends(UNI)):
    r = await db.report_views.delete_one({"id": view_id, "company_id": user["company_id"], "user_id": user["id"]})
    if not r.deleted_count:
        raise ApiError(404, "View not found", "NOT_FOUND")
    await write_audit(user, "universal.view.delete", "report_view", view_id, ip=client_ip(request))
    return {"ok": True}
