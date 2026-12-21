"""Phase A1: Powerful reports · Financials API. Read-only: every figure comes from reports_powerful (ledger summary +
services.definitions). Saved views are the only write (the viewer's own filter sets)."""

import asyncio
import hashlib
import json
import re
import time
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from core.company_scope import stable_order
from db import db
from deps import report_scope_filter, require_any
from reports_powerful import base as B
from reports_powerful import (
    cus1,
    cus2,
    cus3,
    cus4,
    cus5,
    enq,
    export,
    export_pool,
    fin1,
    fin2,
    fin3,
    fin4,
    fin5,
    inv,
    prj,
    sal,
)
from reports_v3 import leads as LD
from services import jewels, ttlcache
from utils import ApiError, client_ip, now_iso, write_audit

router = APIRouter(prefix="/powerful", tags=["powerful-reports"])
from services.report_access import (  # noqa: E402  B1b: ONE report gate (own code OR today's shared code)
    ENQ_PERMS,
    all_view_codes,
    may_open,
    opened_as,
    powerful_shared,
)

VIEW = require_any(*sorted(all_view_codes()), fresh=True)  # A2: opens on ANY Powerful report · R1: perms read now
REPORTS = [
    {"code": "FIN-1", "name": "Money Position", "question": "Where is all our money right now?", "ready": True},
    {
        "code": "FIN-2",
        "name": "Collections",
        "question": "How much came in, when, how, and into which bank?",
        "ready": True,
    },
    {"code": "FIN-3", "name": "Dues & Ageing", "question": "Who owes what, and for how long?", "ready": True},
    {"code": "FIN-4", "name": "GST Register", "question": "What GST did we bill, by rate and month?", "ready": True},
    {
        "code": "FIN-5",
        "name": "Forecast",
        "question": "What money should come in over the next 12 months?",
        "ready": True,
    },
]
CUS_REPORTS: list[dict] = [  # A2: filled pocket by pocket; a section appears only once one of its reports is built
    {"code": "CUS-1", "name": "Customer 360 Statement Book",
     "question": "Everything about one customer, or all of them, one page each.", "ready": True},
    {"code": "CUS-2", "name": "Payment Behaviour Scorecard", "question": "Who pays on time and who doesn't?",
     "ready": True},
    {"code": "CUS-3", "name": "Today's Collection Call List", "question": "Whom do we call today, and about what?",
     "ready": True},
    {"code": "CUS-4", "name": "KYC & Documents Readiness", "question": "Whose papers are complete, and what is missing?",
     "ready": True},
    {"code": "CUS-5", "name": "Cancellations, Transfers, Refunds & Waivers",
     "question": "What did we lose, move or give away, and what do we still owe back?", "ready": True},
]  # fmt: skip
INV_REPORTS: list[dict] = [
    {"code": "INV-1", "name": "Flat Status Board", "question": "What is sold, held and free, flat by flat?", "ready": True},
    {"code": "INV-2", "name": "Unsold Stock & Price List", "question": "What is the unsold stock worth, and at what price?",
     "ready": True},
    {"code": "INV-3", "name": "Flat-type Mix & Rate Realisation", "question": "Which flat types sell, and at what real rate?",
     "ready": True},
    {"code": "INV-4", "name": "Holds, Blocks & Landowner Units", "question": "Which flats are out of sale, and until when?",
     "ready": True},
    {"code": "INV-5", "name": "Parking & Add-ons", "question": "Parking and extras: allotted, free, and their value",
     "ready": True},
]  # fmt: skip
PRJ_REPORTS: list[dict] = [
    {"code": "PRJ-1", "name": "Project Snapshot", "question": "How is this project doing, in one look?", "ready": True},
    {"code": "PRJ-2", "name": "Construction vs Billing", "question": "Have we billed every completed stage?", "ready": True},
    {"code": "PRJ-3", "name": "Next Demands Forecast", "question": "When the next stage completes, how much gets billed?",
     "ready": True},
    {"code": "PRJ-4", "name": "Tower & Project Comparison", "question": "Which tower or project is ahead, and which is behind?",
     "ready": True},
    {"code": "PRJ-5", "name": "Milestones & Delays", "question": "Are stages on time, and what does delay cost in collections?",
     "ready": True},
]  # fmt: skip
ENQ_REPORTS: list[dict] = [
    {"code": "ENQ-1", "name": "Inquiry Funnel", "question": "How many inquiries turn into bookings?", "ready": True},
    {"code": "ENQ-2", "name": "Source Performance", "question": "Which sources bring real buyers?", "ready": True},
    {"code": "ENQ-3", "name": "Follow-up Discipline & Response Time", "question": "Do we reply fast and follow up on time?",
     "ready": True},
    {"code": "ENQ-4", "name": "Site Visits & Conversion", "question": "Do visits turn into bookings?", "ready": True},
    {"code": "ENQ-5", "name": "Team Pipeline, Lead Ageing & Lost Reasons",
     "question": "What is each person's pipeline, and why do we lose?", "ready": True},
]  # fmt: skip
SAL_REPORTS: list[dict] = [
    {"code": "SAL-1", "name": "Booking Register", "question": "What did we book, and are the agreements signed?", "ready": True},
    {"code": "SAL-2", "name": "Sales Summary & Velocity", "question": "How fast are we selling, and how long will the stock last?",
     "ready": True},
    {"code": "SAL-3", "name": "Discounts & Price Changes", "question": "How much do we give away, and how have prices moved?",
     "ready": True},
    {"code": "SAL-4", "name": "Sales Team Performance", "question": "Who sells, converts and collects best?", "ready": True},
    {"code": "SAL-5", "name": "Booking Health", "question": "Which bookings are healthy, on watch or at risk, and why?", "ready": True},
]  # fmt: skip
SECTIONS = [("fin", "Financials", REPORTS), ("cus", "Customers", CUS_REPORTS), ("inv", "Inventories", INV_REPORTS),
            ("prj", "Projects", PRJ_REPORTS), ("enq", "Inquiries", ENQ_REPORTS),
            ("sal", "Sales & Bookings", SAL_REPORTS)]  # fmt: skip
BUILDERS = {"FIN-1": fin1.build, "FIN-2": fin2.build, "FIN-3": fin3.build, "FIN-4": fin4.build, "FIN-5": fin5.build,
            "CUS-1": cus1.build, "CUS-2": cus2.build, "CUS-3": cus3.build, "CUS-4": cus4.build,
            "CUS-5": cus5.build, **inv.BUILDERS, **prj.BUILDERS, **enq.BUILDERS, **sal.BUILDERS}  # fmt: skip


_perms = powerful_shared


def _may(user: dict, code: str) -> bool:
    return may_open(user, code)


def _allow(user: dict, code: str, section: str | None = None) -> None:
    """REQ-771/772: each report keeps the permission of the classic report it replaces; a wrong section is a 404."""
    sec = {"FIN": "fin", "CUS": "cus", "INV": "inv", "PRJ": "prj", "ENQ": "enq", "SAL": "sal"}.get(code[:3])
    if code not in BUILDERS or (section is not None and section != sec):
        raise ApiError(404, f"{code} is not built yet", "NOT_FOUND")
    if not _may(user, code):
        raise ApiError(403, "You do not have access to this report", "FORBIDDEN")


DAY = r"^\d{4}-\d{2}-\d{2}$"


class Filters(BaseModel):
    projects: list[str] = []
    towers: list[str] = []
    flat_types: list[str] = []
    floor_bands: list[str] = []
    facing: list[str] = []
    customer_type: list[str] = []
    sales: list[str] = []
    statuses: list[str] = []
    modes: list[str] = []
    banks: list[str] = []
    clearing: list[str] = []
    received_by: list[str] = []
    sources: list[str] = []  # A5: lead source
    as_of: str | None = Field(default=None, pattern=DAY)
    from_date: str | None = Field(default=None, pattern=DAY)
    to_date: str | None = Field(default=None, pattern=DAY)


class RunBody(BaseModel):
    filters: Filters = Field(default_factory=Filters)


class DrillBody(RunBody):
    by: str = Field(
        pattern="^(tower|project|all|day|bank|mode|kind|band|booking|flow|month|rate|bucket|customer|type|score|cube)$"
    )
    id: str | None = None


class ViewBody(BaseModel):
    report: str = Field(pattern="^(FIN|CUS|INV|PRJ|ENQ|SAL)-[1-5]$")
    name: str = Field(min_length=1, max_length=60)
    filters: Filters
    tab: str | None = None


P5_KEY = re.compile(r"p5|cash", re.IGNORECASE)


def _strip_p5(x, account_only: bool):
    """Q-131: an Account-only viewer gets no P5 / cash key at all, not even a zero."""
    if not account_only:
        return x
    if isinstance(x, dict):
        return {k: _strip_p5(v, True) for k, v in x.items() if not P5_KEY.search(k)}
    if isinstance(x, list):
        return [_strip_p5(v, True) for v in x]
    return x


@router.get("/sections")
async def sections(user: dict = Depends(VIEW)):
    """B1: the Powerful sections this user may open (same _may rule as the landing) — the hub cards follow it."""
    return {"sections": [k for k, _n, rs in SECTIONS if any(_may(user, r["code"]) for r in rs)]}


@router.get("/meta")
async def meta(user: dict = Depends(VIEW)):
    """Filter options from real data, the stored jewel of every project and tower, and the viewer's P5 rule."""
    cid, p5 = user["company_id"], B.sees_p5(user)
    lk = await B.lookups(cid)
    ja = await jewels.assignments(cid)  # live: a stored jewel always wins
    ms = await B.masters_stamp(
        cid
    )  # A1-e: options move with Masters, not with every receipt (a new receiver: ≤ 10 min)
    opts = await ttlcache.cached(f"pw:meta:{cid}:{ms}", CACHE_S, lambda: _options(cid), stamped=True)
    flats, sales, modes, banks, receivers = opts
    out = _meta(lk, ja, p5, flats, sales, modes, banks, receivers)
    out["reports"] = [r for r in REPORTS if _may(user, r["code"])]
    out["sections"] = [
        {"key": k, "name": n, "reports": [r for r in rs if _may(user, r["code"])]}
        for k, n, rs in SECTIONS
        if any(_may(user, r["code"]) for r in rs)
    ]
    return out


HEADLINES = [  # RC REQ-818: (report, card label, totals key, kind), each the report's own no-filter figure; money in paise
    ("FIN-1", "Balance due", "due", "money"),
    ("FIN-2", "Received this month", "collected", "money"),
    ("FIN-3", "Overdue", "overdue", "money"),
    ("CUS-2", "On-time %", "on_time_pct", "percent"),
    ("CUS-3", "Customers to call now", "call_now", "count"),
    ("CUS-4", "KYC complete %", "complete_pct", "percent"),
    ("INV-1", "Available", "available", "count"),
    ("INV-2", "Unsold", "value", "money"),
    ("PRJ-1", "Sold", "sold_pct", "percent"),
    ("PRJ-2", "Unbilled", "unbilled", "money"),
    ("ENQ-1", "Inquiries this month", "this_month", "count"),
    ("ENQ-3", "Overdue follow-ups", "overdue", "count"),
    ("SAL-1", "Bookings this month", "this_month", "count"),
    ("SAL-5", "At risk", "at_risk", "count"),
]


@router.get("/lead-options")
async def lead_options(user: dict = Depends(VIEW)):
    """A5: Inquiries filter options (project, source, sales person) from the classic lead rows."""
    if not any(_may(user, c) for c in ENQ_PERMS):
        raise ApiError(403, "You do not have access to this report", "FORBIDDEN")
    o = await LD.options(user)
    return {k: [{"id": x["value"], "name": x["label"]} for x in o[k]] for k in ("source", "owner")}


@router.get("/headlines")
async def headlines(user: dict = Depends(VIEW)):
    """RC REQ-819/821: live card figures from the same cached no-filter build each report opens on; only the
    reports this user may open are built, and a failed one is left out (its card keeps the report name)."""
    mine = [h for h in HEADLINES if _may(user, h[0])]
    outs = await asyncio.gather(*(_run(h[0], user, Filters()) for h in mine), return_exceptions=True)
    cards = {}
    for (code, label, key, kind), out in zip(mine, outs, strict=True):
        v = None if isinstance(out, BaseException) else out["totals"].get(key)
        if isinstance(v, int | float) and not isinstance(v, bool):
            cards[code] = {"label": label, "value": v, "kind": kind}
    return {"as_of": fin1.clock.today().isoformat(), "cards": cards}


async def _options(cid: str):
    """The filter options read from data (cached on the shared data stamp)."""
    flats = await db.flats.find({"company_id": cid}, {"_id": 0, "flat_type_code": 1, "facing": 1}).to_list(None)
    sales = await db.bookings.distinct("sales_user_id", {"company_id": cid})
    modes = await db.payments.aggregate(
        [
            {"$match": {"company_id": cid}},
            {"$group": {"_id": "$payment_mode_code", "name": {"$first": "$payment_mode_name"}}},
            {"$sort": {"_id": 1}},
        ]
    ).to_list(None)
    banks = await db.payments.distinct("bank_account_name", {"company_id": cid, "payment_mode_code": {"$ne": "CASH"}})
    receivers = await db.payments.distinct("received_by", {"company_id": cid})
    return [flats, sales, modes, banks, receivers]


def _meta(lk, ja, p5, flats, sales, modes, banks, receivers) -> dict:
    return {
        "reports": REPORTS,
        "account_only": not p5,
        "palette": jewels.PALETTE,
        "meaning": jewels.MEANING,
        "projects": [
            {"id": p["id"], "code": p["code"], "name": p["name"], "jewel": ja["project"].get(p["id"])}
            for p in sorted(lk["projects"].values(), key=lambda p: p["code"])
        ],
        "towers": [
            {"id": b["id"], "name": b["name"], "project_id": b["project_id"], "jewel": ja["tower"].get(b["id"])}
            for b in sorted(
                lk["blocks"].values(),
                key=lambda b: (
                    lk["projects"].get(b["project_id"], {}).get("code", ""),
                    b.get("position") or 0,
                    b["name"],
                ),
            )
        ],
        "flat_types": sorted({(x.get("flat_type_code") or "—").split("-")[0] for x in flats}),
        "floor_bands": [n for n, _, _ in B.FLOOR_BANDS],
        "facing": sorted({x.get("facing") or "—" for x in flats}),
        "customer_type": ["Regular", "Family"],
        "statuses": ["Active", "Completed", "Cancelled"],
        "sales": [{"id": s, "name": lk["users"].get(s, "—")} for s in sales if s],
        "modes": [
            {"id": m["_id"], "name": "P5 mode" if m["_id"] == fin2.P5_MODE else m["name"]}
            for m in modes
            if m["_id"] and (p5 or m["_id"] != fin2.P5_MODE)
        ],
        "banks": sorted({b or "Unassigned" for b in banks}),
        "clearing": list(fin2.CLEARING),
        "received_by": [{"id": u, "name": lk["users"].get(u, "—")} for u in receivers if u],
    }


async def _run(code: str, user: dict, f: Filters, section: str | None = None) -> dict:
    _allow(user, code, section)
    fd = f.model_dump()
    today = fin1.clock.today().isoformat()
    if any((fd.get(k) or "") > today for k in ("as_of", "to_date")):
        raise ApiError(422, "As-of date cannot be in the future", "VALIDATION_ERROR")
    if fd.get("from_date") and fd.get("to_date") and fd["from_date"] > fd["to_date"]:
        raise ApiError(422, "From date is after the to date", "VALIDATION_ERROR")
    # A5: follow-up state moves with the clock, so ENQ-3/ENQ-5 builds are keyed to the minute as well
    tail = f":{int(time.time() // 60)}" if code in enq.LIVE else ""  # a minute bucket, not a date
    async with opened_as(user, code) as u:  # B1b: own-code opens build as today's shared-code holder
        with stable_order():  # ORD1: rows with equal sort keys come back the same way on every run
            return await ttlcache.cached(_key(code, user, fd, today, tail), CACHE_S, lambda: BUILDERS[code](u, fd))


CACHE_S = 600  # A1-d: keyed on the shared data stamp, so any write gives a fresh build; repeats are instant
MEDIA = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def _key(code, user, fd, today, tail=""):
    """Same figures for the same company, P5 rule, report scope, filters and day — never across viewers' rules."""
    rules = [B.sees_p5(user), report_scope_filter(user), fd]
    if code == "CUS-5":  # A2-r1: waivers show only with waiver_register.view, so a cached copy must not cross that rule
        rules.append("reports.waiver_register.view" in user["permissions"])
    scope = json.dumps(rules, sort_keys=True, default=str)
    return f"pw:{code}:{user['company_id']}:{hashlib.sha1(scope.encode()).hexdigest()}:{today}{tail}"


def _public(out):
    return _strip_p5({k: v for k, v in out.items() if k != "items"}, out["account_only"])


@router.post("/fin/{code}")
async def run(code: str, body: RunBody, response: Response, user: dict = Depends(VIEW)):
    return await run_section("fin", code, body, response, user)


@router.post("/fin/{code}/export/{fmt}")
async def export_file(code: str, fmt: str, body: RunBody, request: Request, user: dict = Depends(VIEW)):
    return await export_section("fin", code, fmt, body, request, False, user)


@router.post("/fin/{code}/drill")
async def drill(code: str, body: DrillBody, user: dict = Depends(VIEW)):
    return await drill_section("fin", code, body, user)


@router.post("/{section}/{code}")
async def run_section(section: str, code: str, body: RunBody, response: Response, user: dict = Depends(VIEW)):
    """A2: one route per section (`/powerful/cus/CUS-1`); `/powerful/fin/FIN-n` stays exactly as it was."""
    c = [0, 0]
    B.RECOMPUTED.set(c)
    out = _public(await _run(code, user, body.filters, section))
    response.headers["X-Fin-Rows"] = (
        f"{c[0]}/{c[1]}"  # A1-e: booking rows recomputed / read by this build (0/0 = cached)
    )
    return out


@router.post("/{section}/{code}/export/{fmt}")
async def export_section(
    section: str,
    code: str,
    fmt: str,
    body: RunBody,
    request: Request,
    background: bool = False,
    user: dict = Depends(VIEW),
):
    """Royal PDF / Excel of exactly the JSON the screen shows (P5 keys already stripped for Account-only)."""
    out, fd, today, line = await export_input(section, code, fmt, body.filters, user)
    if (
        code == "CUS-1" and fmt == "pdf" and (background or len(out["customers"]) > BOOK_SYNC)
    ):  # REQ-784: a big book builds in the background, with progress
        return await _book_job(user, fd, out, line)
    res = await export_pool.reserve()  # BW1-r1: the shared worker is busy → the same file, as a book job
    if res is None:
        if code == "CUS-1" and fmt == "pdf":
            job = await _book_job(user, fd, out, line)
        else:
            job = await _file_job(user, code, fmt, lambda: export_bytes(code, fmt, user, fd, today, out, line),
                                  export_name(code, out, today, fmt))  # fmt: skip
        await write_audit(
            user, "report.powerful.export", "powerful_report", code, after={"format": fmt}, ip=client_ip(request)
        )
        return job
    try:
        data = await export_bytes(code, fmt, user, fd, today, out, line, res)
    finally:
        res.release()
    await write_audit(
        user, "report.powerful.export", "powerful_report", code, after={"format": fmt}, ip=client_ip(request)
    )
    return Response(
        data,
        media_type=MEDIA[fmt],
        headers={"Content-Disposition": f'attachment; filename="{export_name(code, out, today, fmt)}"'},
    )


async def export_input(
    section: str, code: str, fmt: str, filters: "Filters", user: dict
) -> tuple[dict, dict, str, str]:
    """The export's input (the website route and the owner app's books, OA-BK): rights, the screen's JSON, filter line."""
    _allow(user, code, section)
    if fmt not in MEDIA:
        raise ApiError(404, "Format must be pdf or xlsx", "NOT_FOUND")
    raw = await _run(code, user, filters, section)
    out = _public(raw)
    if fmt == "xlsx":  # A1 REQ-766 / A2 REQ-812: the "Data" sheet = the detail rows behind every figure, P5-stripped
        out["data_rows"] = _strip_p5(raw["items"], raw["account_only"])
    fd, today = filters.model_dump(), fin1.clock.today().isoformat()
    line = await _filter_line(user, fd)  # only what the viewer set; the scope line already names the period
    return out, fd, today, line


async def export_bytes(code: str, fmt: str, user: dict, fd: dict, today: str, out: dict, line: str, res=None) -> bytes:
    """The file of one export (CUS-1's PDF = the statement book; a big one builds through _book_job's same builder);
    `res` = the worker the website's quick export reserved (BW1-r1)."""
    with stable_order():  # ORD1: the statement book reads its rows in a fixed order too
        return await _export_bytes(code, fmt, user, fd, today, out, line, res)


async def _export_bytes(code, fmt, user, fd, today, out, line, res):
    if code == "CUS-1" and fmt == "pdf":
        return await ttlcache.cached(
            _key(code, user, fd, today, ":book"), CACHE_S, _async_book(user, fd, out, line, res), local=True
        )
    if code == "CUS-1":
        out["book_rows"] = [{**b, "customer": c["customer"]} for c in out["customers"] for b in c["bookings"]]
    build = export.pdf if fmt == "pdf" else export.xlsx
    return await ttlcache.cached(
        _key(code, user, fd, today, f":{fmt}"), CACHE_S, _async(build, code, out, line, res=res), local=True
    )


def export_name(code: str, out: dict, today: str, fmt: str) -> str:
    name = (
        f"{code}-{out['name'].replace(' ', '-').replace('&', 'and')}-{out.get('to_date') or out.get('as_of') or today}"
    )
    return f"{name}.{fmt}"


BOOK_SYNC = 150


async def _book_lines(user: dict, fd: dict, out: dict) -> dict:
    lines: dict = {}
    own = {b["booking_id"]: c["customer_id"] for c in out["customers"] for b in c["bookings"]}
    for x in await cus1.timeline(user, fd, own):
        lines.setdefault(x["customer_id"], []).append(x)
    return _strip_p5(lines, out["account_only"])


def _async_book(user, fd, out, line, res=None):
    async def run_():
        return await export_pool.run(export.book_pdf, out, await _book_lines(user, fd, out), line, res=res)

    return run_


async def _book_job(user: dict, fd: dict, out: dict, line: str) -> Response:
    """The existing report_books store (Universal books): one job row + chunks, status polled by the screen."""

    async def render(jid):
        lines = await _book_lines(user, fd, out)
        await db.report_books.update_one({"id": jid}, {"$set": {"progress": 30}})
        return await export_pool.run(export.book_pdf, out, lines, line)

    n = len(out["customers"])
    extra = {"key": f"CUS-1:{uuid.uuid4()}", "title": "Customer 360 Statement Book", "format": "pdf", "customers": n}
    return await _job(user, extra, render, f"Preparing {n} statements…")


async def _file_job(user: dict, code: str, fmt: str, produce, filename: str) -> Response:
    """BW1-r1: a quick export that found the shared worker busy — the same file, built as a book job (the CUS-1
    contract: 202 + job, polled at /powerful/books/{id}); the cache key is the quick export's own."""

    async def render(_jid):
        return await produce()  # the quick export's own cache key and render

    extra = {"key": f"{code}:{uuid.uuid4()}", "title": filename, "format": fmt, "code": code,
             "filename": filename}  # fmt: skip
    return await _job(user, extra, render, "Preparing your file…")


async def _job(user: dict, extra: dict, render, message: str) -> Response:
    import asyncio

    from routers.universal import BOOT, CHUNK, _disk_ok

    job = {"id": str(uuid.uuid4()), "company_id": user["company_id"], "kind": "powerful", "status": "running",
           "progress": 5, "boot": BOOT, **extra, "by": user["id"], "created_at": now_iso(),
           "created_at_dt": datetime.now(UTC)}  # fmt: skip
    await db.report_books.insert_one(dict(job))

    async def build():
        jid = job["id"]
        try:
            data = await render(jid)
            if not _disk_ok():
                raise RuntimeError("DISK_LOW: /app below 1.5 GB free")
            for k, i in enumerate(range(0, len(data), CHUNK)):
                await db.report_book_chunks.insert_one({"book_id": jid, "n": k, "data": data[i : i + CHUNK],
                                                        "created_at_dt": datetime.now(UTC)})  # fmt: skip
            await db.report_books.update_one(
                {"id": jid}, {"$set": {"status": "done", "progress": 100, "bytes": len(data)}}
            )
        except Exception as e:  # noqa: BLE001 — any failure ends as "stopped", never a partial file
            await db.report_book_chunks.delete_many({"book_id": jid})
            await db.report_books.update_one({"id": jid}, {"$set": {"status": "stopped", "error": str(e)[:200]}})

    TASKS.add(t := asyncio.create_task(build()))
    t.add_done_callback(TASKS.discard)
    job.pop("created_at_dt")
    job["message"] = message
    return JSONResponse(job, status_code=202)


TASKS: set = set()


async def _book(book_id: str, user: dict) -> dict:
    from routers.universal import BOOT

    j = await db.report_books.find_one({"id": book_id, "company_id": user["company_id"], "kind": "powerful"},
                                       {"_id": 0, "created_at_dt": 0})  # fmt: skip
    _allow(user, (j or {}).get("code") or "CUS-1")  # BW1-r1: a converted export keeps its own report's access
    if not j:
        raise ApiError(404, "Book not found", "NOT_FOUND")
    if j["status"] == "running" and j.get("boot") != BOOT:
        await db.report_books.update_one({"id": book_id}, {"$set": {"status": "stopped"}})
        j["status"] = "stopped"
    return j


@router.get("/books/{book_id}")
async def book_status(book_id: str, user: dict = Depends(VIEW)):
    j = await _book(book_id, user)  # BW1-r1: the job's own report decides the access (CUS-1 books: as before)
    if j["status"] == "stopped":
        j["message"] = "Build stopped — try again"
    return j


@router.get("/books/{book_id}/file")
async def book_file(book_id: str, user: dict = Depends(VIEW)):
    j = await _book(book_id, user)
    if j["status"] != "done":
        raise ApiError(409, "The book is not ready yet", "NOT_READY")
    parts = [
        c["data"] async for c in db.report_book_chunks.find({"book_id": book_id}, {"_id": 0, "data": 1}).sort("n", 1)
    ]
    name = j.get("filename") or f"CUS-1-Customer-360-Statement-Book-{fin1.clock.today().isoformat()}.pdf"
    return Response(
        b"".join(parts),
        media_type=MEDIA[j.get("format") or "pdf"],
        headers={"Content-Disposition": f'attachment; filename="{name}"'},
    )


def _async(fn, *a, res=None):
    async def run_():
        return await export_pool.run(fn, *a, res=res)

    return run_


async def _filter_line(user: dict, fd: dict) -> str:
    lk = await B.lookups(user["company_id"])
    names = {k: v["name"] for k, v in (lk["projects"] | lk["blocks"]).items()} | lk["users"]
    if fd.get("banks"):
        names |= {b["id"]: b.get("bank_name") or b.get("name") or b["id"]
                  async for b in db.bank_accounts.find({"id": {"$in": fd["banks"]}}, {"_id": 0})}  # fmt: skip
    if fd.get("modes"):
        names |= {m["code"]: m["name"] async for m in db.payment_modes.find({"code": {"$in": fd["modes"]}}, {"_id": 0})}
    return export.filter_line(fd, names, B.sees_p5(user))


@router.post("/{section}/{code}/drill")
async def drill_section(section: str, code: str, body: DrillBody, user: dict = Depends(VIEW)):
    """The booking rows behind a card, tower or project figure (same rows the totals were summed from)."""
    out = await _run(code, user, body.filters, section)
    if code == "CUS-1" and body.by == "customer":  # the card's bills-and-receipts timeline
        own = {r["booking_id"]: body.id for r in out["items"] if r["customer_id"] == body.id}
        async with opened_as(user, code) as u:
            with stable_order():
                rows = await cus1.timeline(u, body.filters.model_dump(), own)
        return _strip_p5({"rows": rows, "count": len(rows)}, out["account_only"])
    hidden = (body.id == "waivers" and not out.get("waivers_visible")) or (body.id == "forfeit" and out["account_only"])
    if code == "CUS-5" and body.by == "cube" and hidden:  # REQ-811 / waiver_register.view: a hidden cube has no rows
        raise ApiError(403, "You don't have access to this figure", "FORBIDDEN")
    key = {"tower": "tower_id", "project": "project_id", "all": None}.get(body.by, f"k_{body.by}")

    def hit(v):  # k_cube carries every cube a row sits under
        return body.id in v if isinstance(v, list) else v == body.id

    rows = [
        r
        for r in out["items"]
        if (hit(r.get(key)) if key else r.get("k_flow") not in ("prev", "refund"))  # "all" = this period's rows
    ]
    rows.sort(key=lambda r: -r.get("_sort", r.get("due", 0)))
    return _strip_p5({"rows": rows, "count": len(rows)}, out["account_only"])


@router.get("/views")
async def list_views(report: str, user: dict = Depends(VIEW)):
    if report in BUILDERS:
        _allow(user, report)
    return await db.powerful_views.find(
        {"company_id": user["company_id"], "user_id": user["id"], "report": report}, {"_id": 0}
    ).to_list(50)


@router.post("/views")
async def save_view(body: ViewBody, request: Request, user: dict = Depends(VIEW)):
    _allow(user, body.report)
    doc = {
        "id": str(uuid.uuid4()),
        "company_id": user["company_id"],
        "user_id": user["id"],
        **body.model_dump(),
        "created_at": now_iso(),
    }
    await db.powerful_views.insert_one(dict(doc))
    await write_audit(
        user, "powerful.view.save", "powerful_view", doc["id"], after={"name": body.name}, ip=client_ip(request)
    )
    return doc


@router.delete("/views/{view_id}")
async def delete_view(view_id: str, request: Request, user: dict = Depends(VIEW)):
    r = await db.powerful_views.delete_one({"id": view_id, "company_id": user["company_id"], "user_id": user["id"]})
    if not r.deleted_count:
        raise ApiError(404, "Saved view not found", "NOT_FOUND")
    await write_audit(user, "powerful.view.delete", "powerful_view", view_id, ip=client_ip(request))
    return {"ok": True}
