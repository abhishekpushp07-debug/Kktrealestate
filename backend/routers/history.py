"""B2 Global History API (REQ-911…920). Read-only: there is no edit, delete or undo route for history."""

import asyncio
import io
import uuid

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field

from db import db
from deps import require
from reports_powerful import export_pool
from services import history as H
from services.audit_diff import MODULES
from utils import ApiError, now_iso, write_audit

router = APIRouter(prefix="/history", tags=["history"])
VIEW = require("admin.history.view")
EXPORT = require("admin.history.export")
FILTERS = (
    "people",
    "modules",
    "kinds",
    "entity_types",
    "fields",
    "project_id",
    "tower_id",
    "q",
    "date_from",
    "date_to",
)
EXPORT_CAP = 20000
TASKS: set = set()
USER_PROJ = {"_id": 0, "id": 1, "name": 1, "role_id": 1, "phone": 1, "employee_code": 1}


def _filters(people=None, modules=None, kinds=None, entity_types=None, fields=None, project_id=None,
             tower_id=None, q=None, date_from=None, date_to=None) -> dict:  # fmt: skip
    return {k: v for k, v in locals().items() if v}


def _archive(f: dict, archive: bool | None) -> bool:
    return bool(f.get("q")) if archive is None else archive  # REQ-914: record search includes the archive


@router.get("")
async def list_history(
    f: dict = Depends(_filters),
    cursor: str | None = None,
    limit: int = Query(50, ge=1, le=H.LIMIT_MAX),
    archive: bool | None = None,
    user: dict = Depends(VIEW),
):
    try:
        return await H.shaped_page(user, f, cursor, limit, _archive(f, archive))
    except (ValueError, TypeError) as e:
        raise ApiError(400, "That page link is no longer valid — start again from the first page", "BAD_PARAM") from e


@router.get("/count")
async def count_history(f: dict = Depends(_filters), archive: bool | None = None, user: dict = Depends(VIEW)):
    """How many rows match (capped at 100,000 so a count never scans forever)."""
    q, lq = await H.build_query(user, f), await H.build_login_query(user, f)
    n = 0
    for ph, coll, lcoll in H.PHASES:
        if ph == "arch" and not _archive(f, archive):
            break
        for name, qq in ((coll, q), (lcoll, lq)):
            if qq is not None and n < 100000:
                n += await db[name].count_documents(qq, limit=100000 - n)
    return {"count": n, "capped": n >= 100000}


@router.get("/options")
async def options(user: dict = Depends(VIEW)):
    cid = user["company_id"]
    roles = {r["id"]: r["name"] async for r in db.roles.find({}, {"_id": 0, "id": 1, "name": 1})}
    people = [{"id": u["id"], "name": u["name"], "role": roles.get(u.get("role_id")), "phone": u.get("phone"), "code": H.person_code(u)}
              async for u in db.users.find({"company_id": cid}, USER_PROJ).sort("name", 1)]  # fmt: skip
    mods = set(MODULES.values()) | set(await db.audit_logs.distinct("module_name", {"company_id": cid})) - {None}
    if not H.sees_p5(user):
        mods = {m for m in mods if not H.LEAK.search(m)}
    projects = [p async for p in db.projects.find({"company_id": cid}, {"_id": 0, "id": 1, "name": 1}).sort("name", 1)]
    towers = [
        b
        async for b in db.blocks.find({"company_id": cid}, {"_id": 0, "id": 1, "name": 1, "project_id": 1}).sort(
            "name", 1
        )
    ]
    return {
        "people": [{"id": "system", "name": "System (automatic jobs)", "role": "System"}] + people,
        "modules": sorted(mods),
        "kinds": [{"key": k, "label": lbl} for k, (lbl, _rx) in H.KINDS.items()],
        "projects": projects,
        "towers": towers,
    }


@router.get("/record")
async def record_history(entity_type: str, entity_id: str, user: dict = Depends(VIEW)):
    """REQ-915: the record's whole life story, oldest first, hot + archive."""
    rows = await H.rows_where(user, {"entity_type": entity_type, "entity_id": entity_id}, 500)
    look = await H.lookups(user["company_id"], rows)
    return {"items": [s for r in rows if (s := H.shape(r, user, look, full=True))]}


@router.get("/people/{pid}/activity")
async def employee_activity(pid: str, user: dict = Depends(VIEW)):
    """B2b REQ-928: one person's last sign-in and change counts; their timeline is GET /history?people=<id>."""
    return await H.activity(user, pid)


@router.get("/{row_id}")
async def detail(row_id: str, user: dict = Depends(VIEW)):
    r = await H.find_one(user, row_id)
    s = H.shape(r, user, await H.lookups(user["company_id"], [r]), full=True) if r else None
    if not s:
        raise ApiError(404, "History entry not found", "NOT_FOUND")
    return s


@router.get("/{row_id}/around")
async def around(row_id: str, minutes: int = Query(30, ge=1, le=120), user: dict = Depends(VIEW)):
    """REQ-915: everything the same person did within ±30 minutes of this change."""
    r = await H.find_one(user, row_id)
    if not r or not H.shape(r, user, {"people": {}, "names": {}}):
        raise ApiError(404, "History entry not found", "NOT_FOUND")
    lo, hi = H.window(r["created_at"], minutes)
    pid, at = r.get("actor_id") or r.get("user_id"), r["created_at"]

    async def near(a: str, b: str, n: int, asc: bool = True) -> list[dict]:  # HA-r1: their changes + their sign-ins
        t = {"created_at": {"$gte": a, "$lte": b}}
        return await H.rows_where(user, {"actor_id": pid, **t}, n, asc, {"user_id": pid, **t})

    rows = await near(lo, hi, 301) if pid else [r]  # REQ-1319/1320: no known person -> only the clicked entry
    if len(rows) > 300:  # HA (REQ-1313/1314): the nearest 150 on each side of the clicked change, which is always in
        before, after = await near(lo, at, 151, asc=False), await near(at, hi, 151)
        rows = sorted({x["id"]: x for x in before + after}.values(), key=lambda x: (x["created_at"], x["id"]))
    look = await H.lookups(user["company_id"], rows)
    return {"items": [s for x in rows if (s := H.shape(x, user, look))], "from": H.ist(lo), "to": H.ist(hi)}


class ExportIn(BaseModel):
    format: str = Field(pattern="^(xlsx|pdf)$")
    filters: dict = {}
    archive: bool | None = None


def _filter_line(user: dict, f: dict, opts: dict) -> str:
    names = {p["id"]: p["name"] for p in opts["people"]}
    names |= {p["id"]: p["name"] for p in opts["projects"]} | {t["id"]: t["name"] for t in opts["towers"]}
    kinds = {k["key"]: k["label"] for k in opts["kinds"]}
    parts = []
    for k in FILTERS:
        if v := f.get(k):
            vals = [kinds.get(x) or names.get(x) or x for x in str(v).split(",")] if k not in ("q",) else [v]
            parts.append(f"{k.replace('_', ' ').capitalize()}: {', '.join(vals)}")
    return "Filters — " + ("; ".join(parts) if parts else "none (everything you may see)")


@router.post("/exports")
async def start_export(body: ExportIn, user: dict = Depends(EXPORT)):
    """REQ-918: built in the background with progress; the export itself is written to history."""
    f = {k: v for k, v in body.filters.items() if k in FILTERS and v}
    jid = str(uuid.uuid4())
    job = {"id": jid, "company_id": user["company_id"], "user_id": user["id"], "format": body.format, "filters": f,
           "status": "running", "progress": 0, "rows": 0, "created_at": now_iso()}  # fmt: skip
    await db.history_exports.insert_one(dict(job))
    line = _filter_line(user, f, await options(user))
    arch = _archive(f, body.archive)

    async def build():
        try:
            data, n = await export_data(user, f, arch, body.format, line, db.history_exports, jid)
            for k, i in enumerate(range(0, len(data), 8 * 2**20)):
                await db.history_export_chunks.insert_one({"export_id": jid, "n": k, "data": data[i : i + 8 * 2**20]})
            await db.history_exports.update_one({"id": jid}, {"$set": {"status": "ready", "progress": 100, "rows": n}})
            await write_audit(user, "history.export", "history_export", jid, None,
                              {"format": body.format, "filters": f, "rows": n})  # fmt: skip
        except Exception as e:  # noqa: BLE001 — any failure ends as "stopped", never a partial file
            await db.history_exports.update_one({"id": jid}, {"$set": {"status": "stopped", "error": str(e)[:200]}})

    TASKS.add(t := asyncio.create_task(build()))
    t.add_done_callback(TASKS.discard)
    return {"id": jid, "status": "running", "progress": 0}


async def export_data(user: dict, f: dict, arch: bool, fmt: str, line: str, jobs, jid: str) -> tuple[bytes, int]:
    """The export file and its row count (the website's job and the owner app's books, OA-BK); progress on jobs[jid]."""
    total = max(1, min(EXPORT_CAP, (await count_history(f | {}, arch, user))["count"]))
    rows, cur = [], None
    while len(rows) < EXPORT_CAP:
        pg = await H.shaped_page(user, f, cur, H.LIMIT_MAX, arch)
        rows += pg["items"]
        await jobs.update_one({"id": jid}, {"$set": {"progress": min(90, int(90 * len(rows) / total)),
                                                   "rows": len(rows)}})  # fmt: skip
        if not (cur := pg["next_cursor"]):
            break
    rows = rows[:EXPORT_CAP]
    data = await export_pool.run_ctx(  # BW1: the shared export worker, off the API's loop and GIL
        _xlsx if fmt == "xlsx" else _pdf, rows, line, len(rows) >= EXPORT_CAP
    )
    return data, len(rows)


async def _job(jid: str, user: dict) -> dict:
    j = await db.history_exports.find_one(
        {"id": jid, "company_id": user["company_id"], "user_id": user["id"]}, {"_id": 0}
    )
    if not j:
        raise ApiError(404, "Export not found", "NOT_FOUND")
    return j


@router.get("/exports/{jid}")
async def export_status(jid: str, user: dict = Depends(EXPORT)):
    j = await _job(jid, user)
    return {k: j.get(k) for k in ("id", "status", "progress", "rows", "format", "error")}


@router.get("/exports/{jid}/file")
async def export_file(jid: str, user: dict = Depends(EXPORT)):
    j = await _job(jid, user)
    if j["status"] != "ready":
        raise ApiError(409, "The export is not ready yet", "NOT_READY")
    parts = [c["data"] async for c in db.history_export_chunks.find({"export_id": jid}).sort("n", 1)]
    media = {"xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "pdf": "application/pdf"}
    return Response(b"".join(parts), media_type=media[j["format"]],
                    headers={"Content-Disposition": f'attachment; filename="global-history.{j["format"]}"'})  # fmt: skip


COLS = ["When (IST)", "Person", "Role", "What happened", "Module", "Record", "Changes"]


def _cut(v, n: int) -> str:
    v = str(v)
    return v if len(v) <= n else v[: n - 1] + "…"


def _cells(r: dict, n: int = 8_000) -> list:
    """n caps every value (the PDF uses 90 per value / 400 per cell so no row is ever taller than a page)."""
    ch = "; ".join(f"{_cut(c['label'], n)}: {_cut(c['old'], n)} → {_cut(c['new'], n)}" for c in r["changes"])
    more = r["changes_total"] - len(r["changes"])
    out = [r["at_ist"], r["person"]["name"], r["person"].get("role") or "", r["action"], r["module"] or "",
           r["record"]["label"] or "", ch + (f" (+{more} more)" if more > 0 else "")]  # fmt: skip
    return [_cut(x, 4 * n) for x in out]


def _xlsx(rows: list[dict], line: str, capped: bool) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Global history"
    ws.append(["Global history"])
    ws["A1"].font = Font(bold=True, size=14)
    ws.append([line])
    ws.append([f"{len(rows)} rows" + (f" (first {EXPORT_CAP:,} — narrow the filters for the rest)" if capped else "")])
    ws.append(COLS)
    for c in ws[4]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="0E8796")
    for r in rows:
        ws.append(_cells(r))
    for i, w in enumerate((22, 22, 16, 34, 18, 26, 80)):
        ws.column_dimensions[ws.cell(4, i + 1).column_letter].width = w
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:G{ws.max_row}"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


PDF_CHUNK = 300


def _pdf(rows: list[dict], line: str, capped: bool) -> bytes:
    """One pass: pages are kept as canvas states and numbered at the end ("Page x of y"); the table is built in
    300-row chunks that split by row (header repeated), and every value is capped so no row outgrows a page."""
    from xml.sax.saxutils import escape

    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, TableStyle

    from reports_universal.book import SANS, SANS_B
    from services.elite.style import register_fonts

    register_fonts()
    w, h = landscape(A4)
    body = ParagraphStyle("b", fontName=SANS, fontSize=7, leading=9)
    head = [Paragraph(f"<b>{c}</b>", body) for c in COLS]
    style = TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, 0), 0.6, "#0E8796"),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), ["#FFFFFF", "#F4F7F8"])])  # fmt: skip
    foot = f"{len(rows)} rows" + (f" · first {EXPORT_CAP:,} only" if capped else "") + " · KKT ERP"

    class Numbered(Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._pages = []

        def showPage(self):  # noqa: N802 — ReportLab API
            self._pages.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            for st in self._pages:
                self.__dict__.update(st)
                self.setFont(SANS, 7.5)
                self.drawRightString(w - 30, 20, f"Page {self._pageNumber} of {len(self._pages)}")
                super().showPage()
            super().save()

    def page(c, _doc):
        c.saveState()
        c.setFont(SANS_B, 13)
        c.drawString(30, h - 34, "Global history")
        c.setFont(SANS, 7.5)
        c.drawString(30, h - 48, _cut(line, 220))
        c.drawString(30, 20, foot)
        c.restoreState()

    story = []
    for i in range(0, max(len(rows), 1), PDF_CHUNK):
        data = [head] + [[Paragraph(escape(x), body) for x in _cells(r, 90)] for r in rows[i : i + PDF_CHUNK]]
        t = LongTable(data, colWidths=[78, 78, 58, 120, 66, 92, 290], repeatRows=1, splitByRow=1)
        t.setStyle(style)
        story.append(t)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=30, rightMargin=30, topMargin=60, bottomMargin=36,
                            title="Global history", author="KKT ERP")  # fmt: skip
    doc.build(story, onFirstPage=page, onLaterPages=page, canvasmaker=Numbered)
    return buf.getvalue()
