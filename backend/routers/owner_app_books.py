"""OA-BK (REQ-1471…1478): owner-app books over the website's own builders, job store (report_books + chunks, 24 h TTL),
limits and file store. No book logic here: the Universal book is universal._build, a Powerful report's file is
powerful.export_input + export_bytes, the history book is history.export_data; this file only binds a job to a phone."""

import asyncio
import re
import uuid
from datetime import UTC, datetime, timedelta

from pymongo.errors import DuplicateKeyError

from core.errors import ApiError
from db import db
from reports_powerful.base import sees_p5
from routers import history as HR
from routers import powerful as PW
from routers import universal as UR
from services import clock
from services.report_access import may_open
from utils import now_iso, write_audit

FORMATS = ("pdf", "xlsx")
EXPORT_PERM = "admin.history.export"
STALE = timedelta(minutes=30)  # a "running" row this old was cut by a restart: it no longer blocks the phone
TTL = timedelta(hours=24)  # the website's own retention of report_books / chunks (universal._indexes)
VIA = "owner app"
STATUS = {"running": "building", "done": "ready", "stopped": "failed"}
TASKS: set = set()
_ix = False


def slow_down(msg: str, retry: int) -> ApiError:
    return ApiError(429, msg, "SLOW_DOWN", {"retry_after": retry})


def may_make(wu: dict, code: str) -> bool:
    """The website's own gate of each book: UNI (+ UB5's P5), the history export right, each Powerful report's _may."""
    if code == "UNI-BOOK":
        return may_open(wu, "universal") and sees_p5(wu)
    if code == "HISTORY":
        return EXPORT_PERM in wu["permissions"]
    return code in PW.BUILDERS and PW._may(wu, code)


def section(code: str) -> str:
    return next(k for k, _, rs in PW.SECTIONS for r in rs if r["code"] == code)


def kinds(wu: dict, registry: list[dict]) -> list[dict]:
    return [{"id": r["id"].lower(), "code": r["id"], "title": r["name"], "section": r["section"], "formats": list(FORMATS),
             "filters": r["filters"], "dates": r["dates"]}
            for r in registry if r["id"] != "CASH-DAY" and may_make(wu, r["id"])]  # fmt: skip


def parse(spec: dict, filters: dict, opts: dict) -> dict:
    """The book's filters, checked like the app's report filters: known kinds only, list values that exist in the
    company (kinds the catalog lists), dates as YYYY-MM-DD. Anything else → 422 BAD_FILTER."""
    fd: dict = {}
    for k, v in filters.items():
        if k in spec["filters"]:
            vals = [v] if isinstance(v, str) else v
            if not isinstance(vals, list) or not all(isinstance(x, str) and 0 < len(x) <= 100 for x in vals):
                raise ApiError(422, f"{k}: a list of ids", "BAD_FILTER")
            known = opts.get(k)
            if known is not None and not set(vals) <= {o["id"] for o in known}:
                raise ApiError(422, f"{k}: this value does not exist in the company", "BAD_FILTER")
            if vals:
                fd[k] = list(dict.fromkeys(vals))
        elif k in spec["dates"]:
            if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
                raise ApiError(422, f"{k} must be a date (YYYY-MM-DD)", "BAD_FILTER")
            fd[k] = v
        else:
            raise ApiError(422, f"Unknown filter: {k}", "BAD_FILTER")
    return fd


def history_filters(fd: dict) -> dict:
    """The app's history filters → the website's (one project and one tower; people / modules / kinds as CSV)."""
    one = {k: fd.get(k) or [] for k in ("projects", "towers")}
    if any(len(v) > 1 for v in one.values()):
        raise ApiError(422, "History takes one project and one tower at a time", "BAD_FILTER")
    csv = {k: ",".join(fd[k]) for k in ("people", "modules", "kinds") if fd.get(k)}
    return HR._filters(**csv, project_id=next(iter(one["projects"]), None), tower_id=next(iter(one["towers"]), None),
                       date_from=fd.get("date_from"), date_to=fd.get("date_to"))  # fmt: skip


async def _indexes():
    global _ix
    if not _ix:
        await UR._indexes()  # the website's TTL (24 h) on report_books / report_book_chunks
        await db.report_books.create_index(
            "oa_link", unique=True, name="oa_one_running", partialFilterExpression={"oa": True, "status": "running"}
        )  # REQ-1473: one running book per phone, across processes
        _ix = True


async def start(code: str, fmt: str, fd: dict, wu: dict, link: dict, ip: str, base_url: str) -> dict:
    """REQ-1472/1473: a job row in the website's book store, bound to this phone link + company + person."""
    await _indexes()
    if fmt not in FORMATS:
        raise ApiError(422, "Format must be pdf or xlsx", "BAD_FILTER")
    if not UR._disk_ok():
        raise slow_down("Not enough disk space to build a book — try again later", 60)
    cid, now = wu["company_id"], datetime.now(UTC)
    await db.report_books.update_many({"oa": True, "oa_link": link["id"], "status": "running", "created_at_dt": {"$lt": now - STALE}},
                                      {"$set": {"status": "stopped", "error": "cut by a restart"}})  # fmt: skip
    if (
        await db.report_books.count_documents({"company_id": cid, "status": "running", "boot": UR.BOOT})
        >= UR.MAX_BUILDS
    ):
        raise slow_down("Three books are already building — try again in a minute", 60)  # the website's BOOKS_BUSY
    title = {"UNI-BOOK": "Universal report", "HISTORY": "Global history"}.get(code, code)
    job = {"id": str(uuid.uuid4()), "company_id": cid, "oa": True, "oa_link": link["id"], "kind": f"oa:{code}", "code": code,
           "status": "running", "progress": 0, "boot": UR.BOOT, "title": title, "format": fmt, "filters": fd,
           "by": wu["id"], "created_at": now_iso(), "created_at_dt": now}  # fmt: skip
    try:
        await db.report_books.insert_one(dict(job))
    except DuplicateKeyError:
        raise slow_down("A book is already building on this phone — wait for it", 10) from None
    TASKS.add(t := asyncio.create_task(_run(job, wu, link, ip, base_url)))
    t.add_done_callback(TASKS.discard)
    return job


async def _run(job: dict, wu: dict, link: dict, ip: str, base_url: str) -> None:
    jid, code, fmt, fd = job["id"], job["code"], job["format"], job["filters"]
    try:
        if code == "UNI-BOOK":
            sel = UR.Sel(filters=fd, format=fmt)
            await UR._build(job, wu, sel, UR._keys(sel), base_url)  # writes the chunks and done / stopped itself
            done = await db.report_books.find_one({"id": jid}, {"_id": 0, "status": 1})
            if done and done["status"] == "done":
                await db.report_books.update_one(
                    {"id": jid}, {"$set": {"ready_at": now_iso(), "filename": _uni_name(job)}}
                )
            return
        if code == "HISTORY":
            f = history_filters(fd)
            line = HR._filter_line(wu, f, await HR.options(wu))
            data, n = await HR.export_data(wu, f, HR._archive(f, None), fmt, line, db.report_books, jid)
            name, audit = (
                f"global-history.{fmt}",
                ("history.export", "history_export", {"format": fmt, "filters": f, "rows": n}),
            )
        else:
            out, wfd, today, line = await PW.export_input(section(code), code, fmt, PW.Filters(**fd), wu)
            big = (
                code == "CUS-1" and fmt == "pdf" and len(out["customers"]) > PW.BOOK_SYNC
            )  # the website's background book
            data = await PW.export_bytes(code, fmt, wu, wfd, today, out, line)
            name = PW.export_name(code, out, today, fmt)
            audit = None if big else ("report.powerful.export", "powerful_report", {"format": fmt})
        await _store(jid, data, name)
        if audit:  # the same History row the website writes for this export, tagged "via owner app"
            act, et, after = audit
            eid = jid if code == "HISTORY" else code
            await write_audit(wu, act, et, eid, None, after | {"via": VIA, "device": link["device_name"]}, ip=ip)
    except Exception as e:  # noqa: BLE001 — any failure ends as "stopped", never a partial file
        await db.report_book_chunks.delete_many({"book_id": jid})
        await db.report_books.update_one({"id": jid}, {"$set": {"status": "stopped", "error": str(e)[:200]}})


def _uni_name(job: dict) -> str:
    return f"{job['title'].replace(' ', '-')}-{clock.day_of(job['created_at'])}.{job['format']}"


async def _store(jid: str, data: bytes, name: str) -> None:
    if not UR._disk_ok():
        raise RuntimeError("DISK_LOW: /app below 1.5 GB free")
    for n, i in enumerate(range(0, len(data), UR.CHUNK)):
        await db.report_book_chunks.insert_one({"book_id": jid, "n": n, "data": data[i : i + UR.CHUNK],
                                                "created_at_dt": datetime.now(UTC)})  # fmt: skip
    await db.report_books.update_one({"id": jid}, {"$set": {"status": "done", "progress": 100, "bytes": len(data),
                                                            "ready_at": now_iso(), "filename": name}})  # fmt: skip


async def mine(book_id: str, link: dict) -> dict | None:
    """REQ-1475: only this phone link's own book in its company, inside the 24 h retention; anything else is None."""
    j = await db.report_books.find_one({"id": book_id, "company_id": link["company_id"], "oa": True, "oa_link": link["id"]},
                                       {"_id": 0})  # fmt: skip
    if not j or j["created_at_dt"].replace(tzinfo=UTC) < datetime.now(UTC) - TTL:
        return None
    return j


async def mine_all(link: dict, limit: int = 50) -> list[dict]:
    """REQ-1641: this phone link's books in its company inside the 24 h retention, recent first."""
    q = {
        "company_id": link["company_id"],
        "oa": True,
        "oa_link": link["id"],
        "created_at_dt": {"$gte": datetime.now(UTC) - TTL},
    }
    return await db.report_books.find(q, {"_id": 0}).sort("created_at_dt", -1).limit(limit).to_list(limit)


def status(j: dict) -> dict:
    st = j["status"]
    if (
        st == "running"
        and j.get("boot") != UR.BOOT
        and j["created_at_dt"].replace(tzinfo=UTC) < datetime.now(UTC) - STALE
    ):
        st = "stopped"
    out = {
        "id": j["id"],
        "kind": j["code"].lower(),
        "format": j["format"],
        "status": STATUS[st],
        "progress": j.get("progress", 0),
    }
    if st == "done":
        out |= {"pages": j.get("pages"), "bytes": j.get("bytes"), "ready_at": j.get("ready_at")}
    return out


async def file_bytes(j: dict) -> bytes | None:
    if j["status"] != "done":
        return None
    data = b"".join([c["data"] async for c in db.report_book_chunks.find({"book_id": j["id"]}).sort("n", 1)])
    return data if len(data) == j.get("bytes") else None  # a chunk already gone (TTL) → not found, never a cut file
