"""LR1 (REQ-1880…1888): Launch reset. The Owner clears the test data of HIS company before launch. Plan, keep/delete
table and defaults: memory/qa/phaseLR1/lr1_plan.md. Order like first_launch: verified backup → lock → delete → rebuild →
integrity → audit row → unlock last; an interrupted run stays locked and a re-run finishes it."""

import asyncio
import logging
import uuid
from datetime import UTC, datetime, timedelta

from core import company_scope as cs
from db import db
from services import clock
from utils import ApiError, write_audit

log = logging.getLogger("kkt.launch_reset")
MESSAGE = "Launch reset in progress — back in a few minutes"
REFUSAL = (409, MESSAGE, "LAUNCH_RESET")
GAP = timedelta(minutes=10)
TASKS: set = set()
RUNNING: set = set()  # run ids alive in this worker (a "running" state without one = interrupted)

ALWAYS = (
    "customers", "customer_merges", "family_members", "portal_accounts", "portal_refresh_tokens", "leads", "site_visits",
    "brochure_downloads", "brochure_tokens", "bookings", "demands", "payments", "ledger_entries", "refunds", "waivers",
    "contra_entries", "cash_openings", "loan_disbursements", "loan_repayments", "loan_notices", "doc_numbers",
    "number_skips", "counters", "generated_documents", "doc_share_links", "doc_verifications", "letter_queue", "exports",
    "export_jobs", "history_exports", "history_export_chunks", "report_books", "report_book_chunks", "import_batches",
    "communications", "messages", "reminders", "notifications", "notifications_archive", "service_requests",
    "service_tickets", "support_tickets", "owner_app_idempotency", "block_summaries", "customer_summaries",
    "project_summaries", "dashboard_snapshots", "monthly_buckets", "cache", "cache_stamps", "report_cache",
    "integrity_reports", "trends_watermarks",
)  # fmt: skip
SETUP = (
    "projects", "blocks", "flats", "parking_slots", "rate_cards", "payment_plans", "payment_plan_assignments",
    "construction_stages", "construction_stage_plans", "construction_photos", "project_loans", "jewel_assignments",
    "notices", "cms_pages", "cms_posts", "cms_banners", "cms_gallery", "cms_media", "cms_people", "cms_testimonials",
)  # fmt: skip
FILES = ("files", "uploads", "media_uploads", "documents")
BUSINESS_OWNERS = ["booking", "customer", "co_applicant", "lead", "ticket", "payment", "demand", "refund", "waiver"]
SETUP_OWNERS = ["project", "block", "flat", "milestone", "cms"]
SETTINGS_GONE = ["integrity_last_report", "integrity_last_heal", "example_booking_id", "alerts_notified"]
LABELS = {"customers": "Customers", "leads": "Leads", "site_visits": "Site visits", "bookings": "Bookings",
          "demands": "Bills / demands", "payments": "Receipts / payments", "refunds": "Refunds", "waivers": "Waivers",
          "generated_documents": "Generated documents", "messages": "Messages", "reminders": "Reminders",
          "notifications": "Notifications", "projects": "Projects", "blocks": "Towers", "flats": "Flats",
          "payment_plans": "Payment plans", "rate_cards": "Rate cards", "parking_slots": "Parking slots",
          "users": "Staff logins", "roles": "Roles", "owner_app_links": "Owner-app phone links"}  # fmt: skip


def phrase(code: str) -> str:
    return f"RESET {code} FOR LAUNCH"


def plan(cid: str, keep_setup: bool, now: datetime) -> dict[str, dict]:
    """collection → filter of what goes (company-scoped; never another company's rows)."""
    m = lambda c: cs.company_match(c, cid)
    out = {c: m(c) for c in ALWAYS + (() if keep_setup else SETUP)}
    owners = BUSINESS_OWNERS + ([] if keep_setup else SETUP_OWNERS)
    for c in FILES:
        out[c] = {**m(c), "$or": [{"entity_type": {"$in": owners}}, {"booking_id": {"$nin": [None, ""]}},
                                  {"customer_id": {"$nin": [None, ""]}}]}  # fmt: skip
    old = (now - timedelta(days=30)).isoformat()
    # audit_logs / audit_logs_archive are KEPT: append-only by design (Phase K); see lr1_plan.md §5
    out["settings"] = {**m("settings"), "key": {"$in": SETTINGS_GONE}}
    out["login_events"] = {"company_id": cid, "at": {"$lt": old}}
    out["login_events_archive"] = {"company_id": cid}
    return out


async def _flat_undo(cid: str) -> dict:
    ids = await db.flats.distinct("id", cs.company_match("flats", cid))
    return {"items.flat_id": {"$in": ids}}


async def counts(cid: str, keep_setup: bool) -> dict:
    with cs.platform("launch reset: counts"):
        p = plan(cid, keep_setup, datetime.now(UTC)) | {"flat_status_undo": await _flat_undo(cid)}
        gone = {c: await db[c].count_documents(q) for c, q in p.items()}
        kept = {c: await db[c].count_documents(cs.company_match(c, cid)) for c in
                (("projects", "blocks", "flats", "payment_plans", "rate_cards", "parking_slots") if keep_setup else ())
                + ("users", "roles", "owner_app_links")}  # fmt: skip
        names = await db.projects.distinct("name", cs.company_match("projects", cid))
    return {"delete": {c: n for c, n in gone.items() if n}, "keep": kept, "projects": sorted(names), "labels": LABELS}


async def state(cid: str) -> dict:
    with cs.platform("launch reset: state"):
        co = await db.companies.find_one({"id": cid}, {"_id": 0, "launch_reset": 1, "company_code": 1})
    lr = (co or {}).get("launch_reset") or {}
    return {"code": (co or {}).get("company_code"), **lr, "live": lr.get("run_id") in RUNNING}


async def _set(cid: str, **kw) -> None:
    with cs.platform("launch reset: progress"):
        await db.companies.update_one({"id": cid}, {"$set": {f"launch_reset.{k}": v for k, v in kw.items()}})


async def start(user: dict, keep_setup: bool, typed: str, pin: str) -> dict:
    from services import staff_auth as S

    cid = user["company_id"]
    st = await state(cid)
    resume = st.get("state") == "running"
    if (typed or "").strip() != phrase(st["code"]):
        raise ApiError(400, f'Type the phrase exactly: "{phrase(st["code"])}"', "PHRASE_MISMATCH")
    with cs.platform("launch reset: PIN"):
        ph = (await db.users.find_one({"id": user["id"]}, {"_id": 0, "pin_hash": 1}) or {}).get("pin_hash")
    if not await S.averify_pin(pin or "", ph):
        raise ApiError(403, "Wrong PIN", "WRONG_PIN")
    if st.get("live"):
        raise ApiError(409, "A launch reset is already running", "ALREADY_RUNNING")
    last = st.get("finished_at") if st.get("state") == "done" else None  # a refused run may retry at once
    if not resume and last and datetime.now(UTC) - datetime.fromisoformat(last) < GAP:
        wait = GAP - (datetime.now(UTC) - datetime.fromisoformat(last))
        raise ApiError(
            409, f"Launch reset ran a moment ago — wait {int(wait.total_seconds() // 60) + 1} min", "TOO_SOON"
        )
    keep = st.get("keep_setup", keep_setup) if resume else keep_setup
    rid = st["run_id"] if resume else uuid.uuid4().hex[:12]
    if not resume:
        with cs.platform("launch reset: begin"):
            await db.companies.update_one({"id": cid}, {"$set": {"launch_reset": {
                "run_id": rid, "state": "backup", "step": "Backup", "pct": 5, "keep_setup": keep, "by": user.get("email"),
                "started_at": datetime.now(UTC).isoformat(), "backup_id": None, "error": None}}})  # fmt: skip
    t = asyncio.get_running_loop().create_task(_run(cid, rid, keep, resume, user))
    TASKS.add(t)
    t.add_done_callback(TASKS.discard)
    return {"run_id": rid, "resume": resume, "keep_setup": keep}


async def _run(cid: str, rid: str, keep: bool, resume: bool, user: dict) -> None:
    RUNNING.add(rid)
    try:
        if not resume:
            from services import backup_py

            b = await backup_py.run("launch reset", user)
            if not b.get("verified"):
                await _set(cid, state="refused", step="Backup failed — nothing was deleted", pct=100,
                           error=b.get("reason") or "backup not verified", finished_at=None, backup_id=b.get("id"))  # fmt: skip
                return
            await _set(cid, backup_id=b["id"], state="running", step="Locked", pct=20)
            cs.RESETTING.add(cid)
        await finish(cid, keep, user)
    except Exception as e:
        log.exception("launch reset failed")
        await _set(cid, error=f"{type(e).__name__}: {str(e)[:200]}")
    finally:
        RUNNING.discard(rid)


async def finish(cid: str, keep: bool, user: dict) -> dict:
    cs.RESETTING.add(cid)
    gone: dict = {}
    with cs.platform("launch reset: delete"):
        for sweep in (1, 2):  # the second sweep takes what a background job wrote meanwhile
            p = plan(cid, keep, datetime.now(UTC)) | {"flat_status_undo": await _flat_undo(cid)}
            for i, (c, q) in enumerate(p.items()):
                target = db.ledger_entries.raw("launch reset") if c == "ledger_entries" else db[c]
                n = (await target.delete_many(q)).deleted_count
                gone[c] = gone.get(c, 0) + n
                if sweep == 1 and i % 8 == 0:
                    await _set(cid, step=f"Deleting · {LABELS.get(c, c)}", pct=20 + int(50 * i / len(p)))
        if keep:
            await _set(cid, step="Flats back to Available", pct=72)
            await db.flats.update_many(cs.company_match("flats", cid), {
                "$set": {"status": "Available", "booking_id": None, "status_changed_at": datetime.now(UTC).isoformat()},
                "$unset": {"hold": "", "customer_id": "", "customer_name": "", "booking_number": ""}, "$inc": {"version": 1}})  # fmt: skip
            await db.parking_slots.update_many(cs.company_match("parking_slots", cid), [{"$set": {
                "status": {"$cond": [{"$ifNull": ["$flat_id", False]}, "Attached", "Available"]},
                "booking_id": None, "customer_id": None}}])  # fmt: skip
    await _set(cid, step="Rebuilding numbers and summaries", pct=80)
    await _rebuild(cid)
    await _set(cid, step="Integrity check", pct=92)
    left = await check(cid, keep)
    ok = not left
    st = await state(cid)
    counts_ = {c: n for c, n in gone.items() if n}
    kept = (await counts(cid, keep))["keep"]  # LR2c: the summary PDF shows what stayed too
    await write_audit(user, "admin.launch_reset", "company", cid, after={
        "title": "Launch reset", "keep_setup": keep, "backup_id": st.get("backup_id"), "counts": counts_,
        "kept": kept, "started_at": st.get("started_at"), "integrity_ok": ok, "left": left,
        "by": user.get("email")}, company_id=cid)  # fmt: skip
    await _set(cid, state="done", step="Done", pct=100, counts=counts_, kept=kept, integrity_ok=ok,
               finished_at=datetime.now(UTC).isoformat(), error=None)  # fmt: skip
    with cs.platform("launch reset: last"):  # LR2: survives a later refused attempt (that rewrites launch_reset)
        await db.companies.update_one({"id": cid}, {"$set": {"launch_reset_last": {
            "run_id": st.get("run_id"), "started_at": st.get("started_at"), "finished_at": datetime.now(UTC).isoformat(),
            "keep_setup": keep, "ready_dismissed": False}}})  # fmt: skip
    cs.RESETTING.discard(cid)  # last: from here the company works again
    return counts_


async def _rebuild(cid: str) -> None:
    """Only this company's counts and read models (the global rebuild helpers would rewrite every company's rows)."""
    from services import counters, read_models, trends

    with cs.platform("launch reset: rebuild"):
        bids = await db.blocks.distinct("id", cs.company_match("blocks", cid))
        pids = await db.projects.distinct("id", cs.company_match("projects", cid))
    with cs.use_company(cid, "launch reset: rebuild"):
        for b in bids:
            await counters.recompute_block_counts(b)
            await read_models.refresh_block(b)
        for p in pids:
            await counters.recompute_project_counts(p)
            await read_models.refresh_project(p)
        await read_models._invalidate_read_caches()
        await trends.on_dirty(set(pids), set(), {cid})


async def check(cid: str, keep: bool) -> dict:
    """Q-1742: what the reset must have removed is 0 (per collection); kept flats are all Available."""
    with cs.platform("launch reset: check"):
        p = plan(cid, keep, datetime.now(UTC))
        left = {c: n for c, q in p.items() if c not in cs.READ_MODELS | {"trends_watermarks"}
                and (n := await db[c].count_documents(q))}  # fmt: skip
        busy = await db.flats.count_documents({**cs.company_match("flats", cid), "status": {"$ne": "Available"}})
    return left | ({"flats_not_available": busy} if busy else {})


def since(company: dict | None) -> str | None:
    """LR2a: Activity's display floor = the start of the latest finished reset (display only; no row changes)."""
    return ((company or {}).get("launch_reset_last") or {}).get("started_at")


async def _last(cid: str) -> dict:
    with cs.platform("launch reset: last"):
        co = await db.companies.find_one({"id": cid}, {"_id": 0, "launch_reset_last": 1, "logo_file_id": 1})
    return co or {}


async def ready(cid: str) -> dict:
    """LR2b: the "Ready for launch" ticks, from real data, after a finished reset."""
    co = await _last(cid)
    st = co.get("launch_reset_last") or {}
    if not st:
        return {"show": False, "items": []}
    m = lambda c, **q: {**cs.company_match(c, cid), **q}
    with cs.platform("launch reset: ready"):
        n = lambda c, **q: db[c].count_documents(m(c, **q), limit=1)
        from services import staff_auth as S

        staff = m("users", is_active=True, is_company_owner={"$ne": True}, email={"$ne": S.owner_email() or None})
        staff_n = await db.users.count_documents(staff)
        no_pin = await db.users.count_documents({**staff, "pin_hash": {"$in": [None, ""]}})
        rates = await n("rate_cards") or await n("flats", cost={"$nin": [None, {}]})
        items = [("logo", "Company logo set", bool(co.get("logo_file_id")), "/settings")]
        if not st.get("keep_setup"):
            items.append(("project", "A project, tower and flat added",
                          bool(await n("projects") and await n("blocks") and await n("flats")), "/projects"))  # fmt: skip
        items += [
            ("rates", "Rates or price list set", bool(rates), "/flats"),
            ("plan", "Payment plan set", bool(await n("payment_plans")), "/projects"),
            (
                "staff",
                "Staff invited with a PIN" + (f" · {no_pin} without PIN" if no_pin else ""),
                staff_n > 0 and no_pin == 0,
                "/users",
            ),
            ("booking", "First booking", bool(await n("bookings")), "/bookings/new"),
            ("receipt", "First receipt", bool(await n("payments")), "/payments"),
        ]
    out = [{"key": k, "label": lb, "done": d, "to": to} for k, lb, d, to in items]
    show = not st.get("ready_dismissed") and not all(i["done"] for i in out)
    return {"show": show, "items": out, "since": st.get("finished_at"), "no_pin": no_pin}


async def dismiss_ready(cid: str) -> None:
    with cs.platform("launch reset: ready dismissed"):
        await db.companies.update_one({"id": cid, "launch_reset_last": {"$exists": True}},
                                      {"$set": {"launch_reset_last.ready_dismissed": True}})  # fmt: skip


async def summary_pdf(user: dict, audit_id: str | None) -> tuple[bytes, str]:
    """LR2c: one page on the letterhead: who, when, the switch, counts deleted / kept, the backup id."""
    from services import pdf as P

    cid = user["company_id"]
    q = {"company_id": cid, "action": "admin.launch_reset", **({"id": audit_id} if audit_id else {})}
    with cs.platform("launch reset: summary"):
        row = await db.audit_logs.find_one(q, {"_id": 0}, sort=[("created_at", -1)])
        co = await P.company_for_pdf(cid)
    if not row:
        raise ApiError(404, "No finished Launch reset to summarise", "NOT_FOUND")
    a = row.get("after") or {}
    st = await state(cid)  # the audit copy masks token-named keys; the company keeps the latest run's plain counts
    if st.get("state") == "done" and st.get("started_at") and row["created_at"] >= st["started_at"]:
        a = {**a, "counts": st.get("counts") or a.get("counts"), "kept": st.get("kept") or a.get("kept")}
    when = P.fmt_date(clock.day_of(row["created_at"]))
    d = P.BrandedDoc("Launch reset summary", co, number=row["id"][:8].upper(), date=when,
                     verify=P.verify_code("launch_reset", row["id"]))  # fmt: skip
    d.kv([
        ("Run by", row.get("user_name") or a.get("by") or ""),
        ("Started", (a.get("started_at") or "")[:19].replace("T", " ") + " UTC"),
        ("Finished", row["created_at"][:19].replace("T", " ") + " UTC"),
        ("Switch", "Keep project setup (ON)" if a.get("keep_setup") else "Fresh start (OFF)"),
        ("Backup id", a.get("backup_id") or "—"),
        ("Integrity check", "OK" if a.get("integrity_ok") else "See left-over list"),
    ])  # fmt: skip
    gone = sorted((a.get("counts") or {}).items(), key=lambda x: -(x[1] if isinstance(x[1], int) else 0))
    cells = [[LABELS.get(c, c.replace("_", " ")), _n(n)] for c, n in gone]
    half = (len(cells) + 1) // 2  # two columns side by side: one page whatever the count
    rows = [cells[k] + (cells[k + half] if k + half < len(cells) else ["", ""]) for k in range(half)]
    d.table(["Deleted", "Rows", "Deleted", "Rows"], rows, widths=[3, 1, 3, 1], align_right=[1, 3], font_size=7)
    kept = a.get("kept") or {}
    if kept:
        d.table(["Kept", "Rows"], [[LABELS.get(c, c), _n(n)] for c, n in kept.items()], widths=[3, 1],
                align_right=[1])  # fmt: skip
    d.small("Activity history (audit logs) is kept: it is append-only. The backup holds everything as it was.")
    return d.build(), f"launch-reset-{clock.day_of(row['created_at'])}.pdf"


def _n(v) -> str:
    try:
        return f"{int(v):,}"
    except (TypeError, ValueError):
        return str(v)
