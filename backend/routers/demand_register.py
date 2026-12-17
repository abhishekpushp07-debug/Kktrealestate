"""Phase P3 — Demand register: DAY → PROJECT → TOWER grouping with two-sided totals, calendar strip, KPIs, manual demand, void.
Every figure is the demands collection (= ledger Udhar rows); paid comes from the ledger rebuild (demands.paid_paise)."""

import asyncio
import gzip
import hashlib
import re
from collections import OrderedDict
from datetime import date, timedelta

import orjson
from fastapi import APIRouter, Depends, Request, Response
from pydantic import Field

from db import db
from deps import ensure_project_access, report_scope_filter, require
from services import clock, definitions, ttlcache
from services.gapless import DEMAND
from services.ledger import paid_detail, rebuild
from services.ledgers import booking_ledgers
from services.p5_label import p5_json_bytes
from utils import ApiError, StrictModel, base_doc, client_ip, now_iso, write_audit

router = APIRouter(prefix="/demands", tags=["demands"])
STATUSES = ("Open", "Partially Paid", "Paid", "Overdue", "Voided", "Cancelled")
CLOSED = ["Voided", "Cancelled"]  # closed by void or by booking cancellation — never in totals/KPIs
SOURCES = {
    "plan_stage": "Auto: plan × stage",
    "on_booking": "Auto: on booking",
    "manual": "Manual",
    "other_charge": "Other charge",
    "bounce": "Bounce charge",
}


def _source(d: dict) -> str:
    if d.get("source"):
        return d["source"]
    if d.get("trigger_type") == "ON_BOOKING":
        return "on_booking"
    if d.get("trigger_type") in ("STAGE", "ON_STAGE", "POSSESSION", "ON_POSSESSION"):
        return "plan_stage"
    return "plan_stage" if d.get("installment_seq") else "manual"


def _status(d: dict, today: str) -> str:
    if d.get("voided") or d.get("status") == "Voided":
        return "Voided"
    if d.get("status") == "Cancelled":
        return "Cancelled"
    if d.get("status") == "Paid":
        return "Paid"
    if d["due_date"] < today:
        return "Overdue"
    return "Partially Paid" if (d.get("paid_paise") or 0) > 0 else "Open"


def _age_band(d: dict, today: str) -> str | None:
    if d.get("status") in ("Paid", "Cancelled") or d.get("voided") or d["due_date"] >= today:
        return None
    days = (date.fromisoformat(today) - date.fromisoformat(d["due_date"])).days
    return "0-30" if days <= 30 else "31-60" if days <= 60 else "61-90" if days <= 90 else "90+"


def _why(d: dict) -> str:
    bits = [
        d.get("plan_name"),
        d.get("milestone_name") or d.get("installment_name"),
        f"{d['percent']}%" if d.get("percent") is not None else None,
        d.get("trigger"),
    ]
    return " · ".join(str(b) for b in bits if b)


def _row(d: dict, today: str) -> dict:
    other = d.get("other_demand_paise") or 0
    paid = d.get("paid_paise") or 0
    return {
        "id": d["id"],
        "demand_number": d["demand_number"],
        "demand_date": d["demand_date"],
        "due_date": d["due_date"],
        "customer_id": d.get("customer_id"),
        "customer_name": d.get("customer_name"),
        "booking_id": d["booking_id"],
        "booking_number": d.get("booking_number"),
        "flat_number": d.get("flat_number"),
        "project_id": d.get("project_id"),
        "project_name": d.get("project_name"),
        "block_id": d.get("block_id"),
        "block_name": d.get("block_name"),
        "why": _why(d),
        "installment_name": d.get("installment_name"),
        "percent": d.get("percent"),
        "stage": d.get("milestone_name"),
        "cash_paise": d.get("cash_demand_paise") or 0,
        "account_paise": d.get("account_demand_paise") or 0,
        "other_paise": other,
        "total_paise": d.get("total_demand_paise") or 0,
        "paid_paise": paid,
        "balance_paise": 0
        if (d.get("voided") or d.get("status") == "Cancelled")
        else max((d.get("total_demand_paise") or 0) - paid, 0),
        "status": _status(d, today),
        "paid_detail": paid_detail(d),
        "age_band": _age_band(d, today),
        "source": _source(d),
        "source_label": SOURCES.get(_source(d)),
        "voided": bool(d.get("voided")) or d.get("status") == "Cancelled",
        "void_reason": d.get("void_reason"),
        "reminder_sent_at": d.get("reminder_sent_at"),
        "agreement_remark": d.get("agreement_remark"),  # 3O REQ-652: the stored remark, as every other screen shows it
    }


# 3I: exactly the fields a register row reads (_row / _why / _status / _source / _age_band / paid_detail / _enrich)
_ROW_FIELDS = dict.fromkeys(
    (
        "id", "demand_number", "demand_date", "due_date", "customer_id", "customer_name", "booking_id",
        "booking_number", "flat_number", "project_id", "project_name", "block_id", "block_name", "plan_name",
        "milestone_name", "installment_name", "percent", "trigger", "trigger_type", "installment_seq", "source",
        "cash_demand_paise", "account_demand_paise", "other_demand_paise", "total_demand_paise", "paid_paise",
        "paid_parts", "voided", "status", "void_reason", "reminder_sent_at", "agreement_remark",
    ),
    1,
) | {"_id": 0}  # fmt: skip
_SUMS = ("cash_paise", "account_paise", "other_paise", "total_paise", "paid_paise", "balance_paise")


def _tot0() -> dict:
    return {"count": 0, **dict.fromkeys(_SUMS, 0)}


def _add(t: dict, r: dict):
    t["count"] += 1
    if not r["voided"]:
        for k in _SUMS:
            t[k] += r[k]


async def _dead_booking_ids(company_id: str) -> list[str]:
    """Bookings that are not live (Cancelled / transferred-away): their demands never count — even Paid ones belong to the cancellation record."""
    key = f"dreg-dead:{company_id}"

    async def compute():
        return [
            b["id"]
            for b in await db.bookings.find(
                {"company_id": company_id, "status": {"$nin": definitions.LIVE_BOOKING_STATUSES}}, {"_id": 0, "id": 1}
            ).to_list(None)
        ]

    return await ttlcache.cached(key, 30, compute)  # 3G: data-stamped, cross-replica safe


async def _live_only(q: dict, company_id: str) -> dict:
    dead = await _dead_booking_ids(company_id)
    if dead:  # 3I: keep an earlier exclusion (stale_days' "no recent receipt") — it was overwritten before
        prev = (q.get("booking_id") or {}).get("$nin", []) if isinstance(q.get("booking_id"), dict) else []
        q["booking_id"] = {"$nin": list(dict.fromkeys([*prev, *dead]))}
    return q


def _filter(
    user, project_id, block_id, stage, plan, status, source, customer, basis, date_from, date_to, bucket, include_void
):
    today = clock.today_iso()
    q: dict = {"company_id": user["company_id"], **report_scope_filter(user)}
    if not include_void and status not in ("Voided", "Cancelled"):
        q["voided"] = {"$ne": True}
        q["status"] = {"$nin": CLOSED}
    for k, v in (("project_id", project_id), ("block_id", block_id), ("milestone_name", stage), ("plan_name", plan)):
        if v:
            q[k] = v
    field = "due_date" if basis == "due" else "demand_date"
    if date_from or date_to:
        q[field] = {**({"$gte": date_from} if date_from else {}), **({"$lte": date_to} if date_to else {})}
    if status == "Paid":
        q["status"] = "Paid"
    elif status == "Overdue":
        q.update(
            {
                "status": {"$in": definitions.OPEN_DEMAND_STATUSES},
                "due_date": {"$lt": today, **(q.get("due_date") or {})},
            }
        )
    elif status == "Open":
        q.update(
            {
                "status": {"$in": definitions.OPEN_DEMAND_STATUSES},
                "paid_paise": {"$in": [0, None]},
                "due_date": {"$gte": today, **(q.get("due_date") or {})},
            }
        )
    elif status == "Partially Paid":
        q.update(
            {
                "status": {"$in": definitions.OPEN_DEMAND_STATUSES},
                "paid_paise": {"$gt": 0},
                "due_date": {"$gte": today, **(q.get("due_date") or {})},
            }
        )
    elif status == "Voided":
        q["voided"] = True
    elif status == "Cancelled":
        q["status"] = "Cancelled"
    if bucket in ("cash", "account"):
        q[f"{bucket}_demand_paise"] = {"$gt": 0}
    if customer:
        import re

        rx = re.compile(re.escape(customer), re.I)
        q["$or"] = [{"customer_name": rx}, {"booking_number": rx}, {"demand_number": rx}, {"flat_number": rx}]
    return q, field, today


_NAMES = {
    "_id": 0,
    "id": 1,
    "customer_name": 1,
    "booking_number": 1,
    "flat_snapshot.flat_number": 1,
    "project_name": 1,
    "block_name": 1,
    "payment_plan_snapshot.name": 1,
}


async def _names(flt: dict) -> dict:
    return {b["id"]: b for b in await db.bookings.find(flt, _NAMES).to_list(None)}


async def _enrich(rows: list[dict], known: dict | None = None):
    """Demands store ids; attach the names the register shows (bookings carry customer/flat/project/tower names)."""
    bs = dict(known or {})
    missing = list({r["booking_id"] for r in rows} - set(bs))
    if missing:
        bs |= await _names({"id": {"$in": missing}})
    for r in rows:
        b = bs.get(r["booking_id"]) or {}
        r.setdefault("customer_name", b.get("customer_name"))
        r.setdefault("booking_number", b.get("booking_number"))
        r.setdefault("flat_number", (b.get("flat_snapshot") or {}).get("flat_number"))
        r.setdefault("project_name", b.get("project_name"))
        r.setdefault("block_name", b.get("block_name"))
        r.setdefault("plan_name", (b.get("payment_plan_snapshot") or {}).get("name"))
        for k in ("customer_name", "booking_number", "flat_number", "project_name", "block_name", "plan_name"):
            if r.get(k) is None:
                r[k] = {
                    "customer_name": b.get("customer_name"),
                    "booking_number": b.get("booking_number"),
                    "flat_number": (b.get("flat_snapshot") or {}).get("flat_number"),
                    "project_name": b.get("project_name"),
                    "block_name": b.get("block_name"),
                    "plan_name": (b.get("payment_plan_snapshot") or {}).get("name"),
                }[k]
    return rows


def _bridge(per: dict) -> dict:
    """JRN-36: the register lists raised BILLS only; Outstanding also counts demanded other charges. Show the bridge."""
    bills = sum(x[0] for x in per.values())
    other = sum(x[1] for x in per.values())
    out = sum(x[2] for x in per.values())
    return {
        "basis": "Raised bills only (instalment bills). Outstanding also includes billed other charges.",
        "bills_open_paise": bills,
        "other_charges_due_paise": other,
        "adjustment_paise": out - bills - other,  # per-bucket netting (money paid beyond a bill sits on the bucket)
        "outstanding_paise": out,
    }


async def _bridge_parts(user: dict, project_id: str | None, block_id: str | None, ids: list | None = None) -> dict:
    """{booking_id: (open bills, other charges due, outstanding)} for the live bookings in scope (`ids`: only those)."""
    from services.money_snapshot import bills_for

    scope = {
        "company_id": user["company_id"],
        **report_scope_filter(user),
        **({"project_id": project_id} if project_id else {}),
        **({"block_id": block_id} if block_id else {}),
        **({"id": {"$in": ids}} if ids is not None else {}),
    }
    bks = await db.bookings.find(
        definitions.live_bookings_match(scope), {"_id": 0, "id": 1, "summary": 1, "money_rev": 1, "money_snapshot": 1}
    ).to_list(None)
    dem = await bills_for(bks)  # 3I REQ-355: kept-ready bills (open ones = open_demands_match)
    out = {}
    for b in bks:
        o = definitions.outstanding(b.get("summary") or {})
        ds = dem.get(b["id"], [])
        bills = sum(definitions.demand_balance(d) for d in ds if d.get("status") in definitions.OPEN_DEMAND_STATUSES)
        out[b["id"]] = (bills, o["other_charges_paise"], o["total_paise"])
    return out


async def _reconcile(user: dict, project_id: str | None, block_id: str | None) -> dict:
    return _bridge(await _bridge_parts(user, project_id, block_id))


def _assemble(rows: list[dict], rec: dict, basis: str, per_group: int, today: str) -> dict:
    days: dict = {}
    grand = _tot0()
    for r in rows:  # 3I: one pass — every group's totals add up as its rows are placed (was re-summed per group)
        dkey = r["due_date"] if basis == "due" else r["demand_date"]
        dg = days.get(dkey)
        if dg is None:
            dg = days[dkey] = {"date": dkey, "projects": {}, "t": _tot0()}
        pg = dg["projects"].get(r["project_id"])
        if pg is None:
            pg = dg["projects"][r["project_id"]] = {
                "project_id": r["project_id"],
                "project_name": r["project_name"],
                "towers": {},
                "t": _tot0(),
            }
        tg = pg["towers"].get(r["block_id"])
        if tg is None:
            tg = pg["towers"][r["block_id"]] = {
                "block_id": r["block_id"],
                "block_name": r["block_name"],
                "rows": [],
                "t": _tot0(),
            }
        tg["rows"].append(r)
        for t in (grand, dg["t"], pg["t"], tg["t"]):
            _add(t, r)
    out = []
    for dg in sorted(days.values(), key=lambda x: x["date"], reverse=True):
        projects = []
        for pg in sorted(dg["projects"].values(), key=lambda x: x["project_name"] or ""):
            towers = [
                {
                    "block_id": tg["block_id"],
                    "block_name": tg["block_name"],
                    "totals": tg["t"],
                    "rows": tg["rows"][:per_group],
                    "more": max(0, len(tg["rows"]) - per_group),
                }
                for tg in sorted(pg["towers"].values(), key=lambda x: x["block_name"] or "")
            ]
            projects.append(
                {
                    "project_id": pg["project_id"],
                    "project_name": pg["project_name"],
                    "totals": pg["t"],
                    "towers": towers,
                }
            )
        out.append({"date": dg["date"], "totals": dg["t"], "projects": projects})
    return {
        "basis": basis,
        "as_of": today,
        "groups": out,
        "totals": grand,
        "row_count": len(rows),
        "statuses": list(STATUSES),
        "sources": SOURCES,
        "tie_out": {
            "rows_total_paise": sum(r["total_paise"] for r in rows if not r["voided"]),
            "groups_total_paise": sum(g["totals"]["total_paise"] for g in out),
        },
        "reconcile": rec,
    }


# 3I REQ-355: the last answer per filter set, per booking, with the booking markers it was read under. A save that
# moves only money figures re-reads just the bookings whose marker moved (any server: markers live in the database).
_KEPT: "OrderedDict[str, dict]" = OrderedDict()
_KEPT_MAX = 6
_LIMIT = 5000
_NON_MONEY = ("bookings", "leads", "inventory", "service", "other", "bills")


async def _bills(q: dict, field: str, scope: dict, ids: list | None = None) -> list[dict]:
    qq = {"$and": [q, {"booking_id": {"$in": ids}}]} if ids is not None else q
    nf = scope | ({"id": {"$in": ids}} if ids is not None else {})
    raw, known = await asyncio.gather(
        db.demands.find(qq, _ROW_FIELDS).sort([(field, -1), ("demand_number", -1)]).limit(_LIMIT).to_list(None),
        _names(nf),
    )
    return await _enrich(raw, known)


async def _register_rows(user, q, field, today, project_id, block_id, base: str):
    """(rows in register order, bridge). Full read the first time / after a non-money save; else only moved bookings."""
    from services import stamps
    from services.booking_marks import PROJ, mark

    scope = {"company_id": user["company_id"], **report_scope_filter(user)}
    st = await stamps.read(user["company_id"], _NON_MONEY)
    marks = {m["id"]: mark(m) for m in await db.bookings.find(scope, PROJ).to_list(None)}  # markers first, then rows
    nscope = scope | {k: v for k, v in (("project_id", project_id), ("block_id", block_id)) if v}
    prev = _KEPT.get(base)
    moved = None
    if prev is not None and prev["st"] == st and prev["today"] == today:
        moved = [i for i in marks.keys() | prev["marks"].keys() if prev["marks"].get(i) != marks.get(i)]
        if len(moved) > 200:
            moved = None
    if moved is None:
        raw, parts = await asyncio.gather(_bills(q, field, nscope), _bridge_parts(user, project_id, block_id))
        by_bk: dict = {}
        for d in raw:
            by_bk.setdefault(d["booking_id"], []).append(_row(d, today))
    else:
        raw, new_parts = await asyncio.gather(
            _bills(q, field, nscope, moved) if moved else asyncio.sleep(0, []),
            _bridge_parts(user, project_id, block_id, moved) if moved else asyncio.sleep(0, {}),
        )
        by_bk = {k: v for k, v in prev["by_bk"].items() if k not in moved}
        for d in raw:
            by_bk.setdefault(d["booking_id"], []).append(_row(d, today))
        parts = {k: v for k, v in prev["parts"].items() if k not in moved} | new_parts
    rows = [r for rs in by_bk.values() for r in rs]
    rows.sort(key=lambda r: (r[field] or "", r["demand_number"] or ""), reverse=True)  # = the bills' read order
    if len(rows) < _LIMIT and by_bk.keys() <= marks.keys():  # every row's booking is tracked: safe to build on
        _KEPT[base] = {"st": st, "today": today, "marks": marks, "by_bk": by_bk, "parts": parts}
        _KEPT.move_to_end(base)
        while len(_KEPT) > _KEPT_MAX:
            _KEPT.popitem(last=False)
    else:
        _KEPT.pop(base, None)
    return rows, _bridge(parts)


@router.get("/register")
async def register(
    request: Request,
    basis: str = "raised",
    date_from: str | None = None,
    date_to: str | None = None,
    project_id: str | None = None,
    block_id: str | None = None,
    stage: str | None = None,
    plan: str | None = None,
    status: str | None = None,
    source: str | None = None,
    bucket: str | None = None,
    customer: str | None = None,
    include_void: bool = False,
    per_group: int = 50,
    format: str | None = None,
    stale_days: int | None = None,
    user: dict = Depends(require("demands.register.view")),
):
    if project_id:
        ensure_project_access(user, project_id)  # WPS: a project outside the scope is 404
    if basis not in ("raised", "due"):
        raise ApiError(400, "basis must be raised | due", "UNKNOWN_PARAM")
    q, field, today = _filter(
        user,
        project_id,
        block_id,
        stage,
        plan,
        status,
        source,
        customer,
        basis,
        date_from,
        date_to,
        bucket,
        include_void,
    )
    if stale_days:  # Home "Needs attention": part-paid bills with no receipt for N days (services.home_defs)
        from services.home_filters import stale_part_paid_match

        q.update(await stale_part_paid_match(user["company_id"], stale_days))
    if customer and "$or" in q:  # S3.2: demands store ids only — resolve the search against bookings too
        rx = re.compile(re.escape(customer), re.I)
        bids = [
            b["id"]
            async for b in db.bookings.find(
                {
                    "company_id": user["company_id"],
                    "$or": [{"customer_name": rx}, {"booking_number": rx}, {"flat_snapshot.flat_number": rx}],
                },
                {"_id": 0, "id": 1},
            )
        ]
        q["$or"].append({"booking_id": {"$in": bids}})
    if not include_void:
        await _live_only(q, user["company_id"])
    key = f"dreg:{user['company_id']}:{hash(repr(sorted(q.items(), key=str)))}:{per_group}:{source}:{int(bool(user.get('project_scope')))}"

    async def compute():
        from core.timing import Laps

        lap = Laps("dreg")
        rows, rec = await _register_rows(user, q, field, today, project_id, block_id, key)
        lap("read")
        if source:
            rows = [r for r in rows if r["source"] == source]
        data = _assemble(rows, rec, basis, per_group, today)
        one = {r["booking_id"] for r in rows}
        if len(one) == 1:  # 3J REQ-440: the booking view shows the booking's three totals
            from reports_v3.three import PROJ as _PROJ
            from services.price_model import three_totals

            b = await db.bookings.find_one({"id": next(iter(one))}, {**_PROJ, "booking_number": 1}) or {}
            data["booking"] = {
                "id": b.get("id"),
                "booking_number": b.get("booking_number"),
                "three_totals": three_totals(b),
            }
        lap("group")
        # REQ-211: serialise + tag once per cached answer, not on every hit
        raw_body = p5_json_bytes(
            orjson.dumps(data, default=str, option=orjson.OPT_PASSTHROUGH_DATETIME | orjson.OPT_NON_STR_KEYS)
        )
        text = raw_body.decode()  # 3I: orjson ≈ 1/10 the time of json.dumps on the 4 MB answer; same JSON
        gz = gzip.compress(raw_body, 1)  # 3I: compressed once per cached answer; level 1 ≈ ¼ the time of 5
        lap("serial")
        return {"_rows": rows, "_body": text, "_gz": gz, "_etag": '"' + hashlib.sha256(raw_body).hexdigest()[:16] + '"'}

    data = await ttlcache.cached(key, 30, compute)
    rows = data["_rows"]
    if format == "csv":
        from utils import to_csv

        cols = [
            "demand_number",
            "demand_date",
            "due_date",
            "customer_name",
            "booking_number",
            "flat_number",
            "project_name",
            "block_name",
            "why",
            "cash_paise",
            "account_paise",
            "other_paise",
            "total_paise",
            "paid_paise",
            "balance_paise",
            "status",
            "age_band",
            "source_label",
        ]
        return Response(
            content=to_csv([{k: r.get(k) for k in cols} for r in rows]),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="demand-register-{basis}.csv"'},
        )
    etag = data["_etag"]
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers={"ETag": etag})
    gz = "gzip" in (request.headers.get("accept-encoding") or "")
    return Response(
        content=data["_gz"] if gz else data["_body"],
        media_type="application/json",
        headers={"ETag": etag, "Cache-Control": "private, max-age=30", "Vary": "Accept-Encoding"}
        | ({"Content-Encoding": "gzip"} if gz else {}),
    )


@router.get("/calendar")
async def calendar(
    month: str,
    basis: str = "raised",
    project_id: str | None = None,
    block_id: str | None = None,
    user: dict = Depends(require("demands.register.view")),
):
    """Per-day totals for one month (YYYY-MM) — raised or due basis."""
    field = "due_date" if basis == "due" else "demand_date"
    if project_id:
        ensure_project_access(user, project_id)  # SEC1: an explicit project replaced the scope filter → 404 outside it
    y, m = int(month[:4]), int(month[5:7])
    start, end = date(y, m, 1).isoformat(), (date(y + (m == 12), (m % 12) + 1, 1) - timedelta(days=1)).isoformat()
    q = {
        "company_id": user["company_id"],
        **report_scope_filter(user),
        "voided": {"$ne": True},
        "status": {"$nin": CLOSED},
        field: {"$gte": start, "$lte": end},
        **({"project_id": project_id} if project_id else {}),
        **({"block_id": block_id} if block_id else {}),
    }
    await _live_only(q, user["company_id"])
    rows = await db.demands.aggregate(
        [
            {"$match": q},
            {
                "$group": {
                    "_id": f"${field}",
                    "n": {"$sum": 1},
                    "total_paise": {"$sum": "$total_demand_paise"},
                    "paid_paise": {"$sum": {"$ifNull": ["$paid_paise", 0]}},
                }
            },
            {"$sort": {"_id": 1}},
        ]
    ).to_list(None)
    return {
        "month": month,
        "basis": basis,
        "days": [
            {"date": r["_id"], "count": r["n"], "total_paise": r["total_paise"], "paid_paise": r["paid_paise"]}
            for r in rows
        ],
        "max_paise": max([r["total_paise"] for r in rows] or [0]),
    }


@router.get("/kpis")
async def kpis(
    project_id: str | None = None, block_id: str | None = None, user: dict = Depends(require("demands.register.view"))
):
    if project_id:
        ensure_project_access(user, project_id)  # WPS: a project outside the scope is 404
    today = clock.today_iso()
    base = {
        "company_id": user["company_id"],
        **report_scope_filter(user),
        "voided": {"$ne": True},
        "status": {"$nin": CLOSED},
        **({"project_id": project_id} if project_id else {}),
        **({"block_id": block_id} if block_id else {}),
    }
    # Overdue ₹ is THE definitions number: ageing bands of live bookings' outstanding (same function the Outstanding report uses)
    bands, _ = await definitions.ageing_for_bookings(
        definitions.live_bookings_match(
            {
                "company_id": user["company_id"],
                **report_scope_filter(user),
                **({"project_id": project_id} if project_id else {}),
                **({"block_id": block_id} if block_id else {}),
            }
        )
    )
    overdue_paise = definitions.overdue_of(bands)
    overdue_n = await db.demands.count_documents(definitions.overdue_demands_match(extra=base))
    await _live_only(base, user["company_id"])
    wk_end = (date.fromisoformat(today) + timedelta(days=7)).isoformat()
    agg = await db.demands.aggregate(
        [
            {"$match": base},
            {
                "$group": {
                    "_id": None,
                    "raised_today": {"$sum": {"$cond": [{"$eq": ["$demand_date", today]}, "$total_demand_paise", 0]}},
                    "raised_today_n": {"$sum": {"$cond": [{"$eq": ["$demand_date", today]}, 1, 0]}},
                    "raised_month": {
                        "$sum": {
                            "$cond": [
                                {"$eq": [{"$substr": ["$demand_date", 0, 7]}, today[:7]]},
                                "$total_demand_paise",
                                0,
                            ]
                        }
                    },
                    "raised_month_n": {
                        "$sum": {"$cond": [{"$eq": [{"$substr": ["$demand_date", 0, 7]}, today[:7]]}, 1, 0]}
                    },
                    "due_week": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$gte": ["$due_date", today]},
                                        {"$lte": ["$due_date", wk_end]},
                                        {"$ne": ["$status", "Paid"]},
                                    ]
                                },
                                {"$subtract": ["$total_demand_paise", {"$ifNull": ["$paid_paise", 0]}]},
                                0,
                            ]
                        }
                    },
                    "due_week_n": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$gte": ["$due_date", today]},
                                        {"$lte": ["$due_date", wk_end]},
                                        {"$ne": ["$status", "Paid"]},
                                    ]
                                },
                                1,
                                0,
                            ]
                        }
                    },
                    "raised_all": {"$sum": "$total_demand_paise"},
                    "paid_all": {"$sum": {"$ifNull": ["$paid_paise", 0]}},
                }
            },
        ]
    ).to_list(1)
    a = agg[0] if agg else {}
    g = lambda k: a.get(k, 0)  # noqa: E731
    return {
        "raised_today_paise": g("raised_today"),
        "raised_today_count": g("raised_today_n"),
        "raised_month_paise": g("raised_month"),
        "raised_month_count": g("raised_month_n"),
        "due_week_paise": g("due_week"),
        "due_week_count": g("due_week_n"),
        "overdue_paise": overdue_paise,
        "overdue_count": overdue_n,
        "overdue_basis": "definitions.ageing_for_bookings (== Outstanding report)",
        "collection_pct": round(100 * g("paid_all") / g("raised_all"), 1) if g("raised_all") else None,
        "as_of": today,
    }


class ManualDemandIn(StrictModel):
    booking_id: str
    kind: str = "manual"  # manual | other_charge | bounce
    name: str = Field(min_length=2, max_length=120)
    cash_amount: float = Field(default=0, ge=0)
    account_amount: float = Field(default=0, ge=0)
    due_date: str
    demand_date: str | None = None
    note: str | None = Field(default=None, max_length=300)
    preview: bool = False


@router.post("/manual", status_code=201)
async def manual_demand(
    body: ManualDemandIn, request: Request, user: dict = Depends(require("demands.register.create"))
):
    """Manual / other-charge / bounce-charge demand. Flows through the same demands → ledger Udhar path as plan demands."""
    b = await db.bookings.find_one({"id": body.booking_id, "company_id": user["company_id"]}, {"_id": 0})
    if not b:
        raise ApiError(404, "Booking not found", "NOT_FOUND")
    ensure_project_access(user, b["project_id"])
    if b["status"] != "Active":
        raise ApiError(
            422, f"Booking is {b['status']} — demands can only be raised on Active bookings", "BOOKING_NOT_ACTIVE"
        )
    cash, acct = round(body.cash_amount * 100), round(body.account_amount * 100)
    if cash + acct <= 0:
        raise ApiError(422, "Amount must be greater than zero", "VALIDATION_ERROR")
    today = clock.today_iso()
    dd = body.demand_date or today
    if body.due_date < dd:
        raise ApiError(422, "Due date cannot be before the demand date", "VALIDATION_ERROR")
    if body.kind not in ("manual", "other_charge", "bounce"):
        raise ApiError(422, "kind must be manual | other_charge | bounce", "VALIDATION_ERROR")
    s = b.get("summary") or {}
    effect = {
        "udhar_delta_paise": cash + acct,
        "bill_raised_delta_paise": cash + acct,
        "balance_before_paise": s.get("balance_paise"),
        "balance_after_paise": (s.get("balance_paise") or 0) + cash + acct,
        "booking_number": b["booking_number"],
        "customer_name": b.get("customer_name"),
    }
    if body.preview:
        return {"preview": True, "effect": effect}
    co = await db.companies.find_one({"id": user["company_id"]}, {"_id": 0})
    prev = await db.demands.find(
        {"booking_id": b["id"], "voided": {"$ne": True}}, {"_id": 0, "installment_seq": 1, "cumulative_percent": 1}
    ).to_list(None)
    seqs = [d.get("installment_seq") or 0 for d in prev]
    cum = max(
        [d.get("cumulative_percent") or 0 for d in prev] or [0]
    )  # manual demands add Udhar by amount; they do not move the plan's % orders
    d = {
        **base_doc(user, user["company_id"]),
        "booking_id": b["id"],
        "customer_id": b["customer_id"],
        "customer_name": b.get("customer_name"),
        "booking_number": b["booking_number"],
        "project_id": b["project_id"],
        "block_id": b.get("block_id"),
        "flat_id": b.get("flat_id"),
        "flat_number": (b.get("flat_snapshot") or {}).get("flat_number"),
        "project_name": b.get("project_name"),
        "block_name": b.get("block_name"),
        "demand_number": None,
        "installment_seq": max(seqs or [0]) + 100,
        "milestone_seq": max(seqs or [0]) + 100,
        "installment_name": body.name,
        "milestone_name": body.name,
        "trigger": SOURCES[body.kind],
        "trigger_type": "MANUAL",
        "percent": None,
        "cumulative_percent": cum,
        "source": body.kind,
        "note": body.note,
        "cash_demand_paise": cash,
        "account_demand_paise": acct,
        "total_demand_paise": cash + acct,
        "demand_date": dd,
        "due_date": body.due_date,
        "status": "Open",
        "paid_paise": 0,
        "voided": False,
        "posted_at": now_iso(),
    }
    await DEMAND.insert(d, co, date.fromisoformat(dd))  # BK2: the insert takes the number
    d.pop("_id", None)
    await rebuild(b["id"])
    await write_audit(
        user,
        "demand.create",
        "demand",
        d["id"],
        after={
            "demand_number": d["demand_number"],
            "total_paise": d["total_demand_paise"],
            "kind": body.kind,
            "booking_number": b["booking_number"],
        },
        ip=client_ip(request),
    )
    await write_audit(
        user,
        "demand.create",
        "booking",
        b["id"],
        after={
            "demand_number": d["demand_number"],
            "total_paise": d["total_demand_paise"],
            "amount_paise": d["total_demand_paise"],
            "source": body.kind,
            "name": body.name,
            "due_date": body.due_date,
            "manual": True,
        },
        ip=client_ip(request),
    )
    ttlcache.invalidate(f"dreg:{user['company_id']}")
    return {**_row(d, today), "effect": effect}


class VoidIn(StrictModel):
    reason: str = Field(min_length=3, max_length=300)


@router.post("/{demand_id}/void")
async def void_demand(
    demand_id: str, body: VoidIn, request: Request, user: dict = Depends(require("demands.register.void"))
):
    d = await db.demands.find_one({"id": demand_id, "company_id": user["company_id"]}, {"_id": 0})
    if not d:
        raise ApiError(404, "Demand not found", "NOT_FOUND")
    ensure_project_access(user, d["project_id"])
    if d.get("voided"):
        raise ApiError(409, "Demand is already voided — voiding is final", "ALREADY_VOIDED")
    if (d.get("paid_paise") or 0) > 0:
        raise ApiError(409, "Demand has receipts against it — reverse the receipts first", "HAS_PAYMENTS")
    ts = now_iso()
    b0 = await db.bookings.find_one({"id": d["booking_id"]}, {"_id": 0})
    udhar_before = ((await booking_ledgers(b0))["combined"]["summary"].get("total_udhar_paise", 0)) if b0 else 0
    await db.demands.update_one(
        {"id": demand_id},
        {
            "$set": {
                "voided": True,
                "status": "Voided",
                "status_before_void": d["status"],
                "voided_at": ts,
                "voided_by": user["id"],
                "voided_by_name": user["name"],
                "void_reason": body.reason,
                "updated_at": ts,
            }
        },
    )
    await rebuild(d["booking_id"])
    b = await db.bookings.find_one({"id": d["booking_id"]}, {"_id": 0})
    L = (await booking_ledgers(b))["combined"]["summary"] if b else {}
    delta = (
        L.get("total_udhar_paise", 0) - udhar_before
    )  # real ledger delta: 0 when the ledger never carried it (e.g. demand already Cancelled)
    ttlcache.invalidate(f"dreg:{user['company_id']}")
    after = {
        "demand_number": d["demand_number"],
        "status": "Voided",
        "reason": body.reason,
        "udhar_delta_paise": delta,
        "bill_raised_delta_paise": delta,
        "ledger_held_it": delta != 0,
    }
    await write_audit(
        user,
        "demand.void",
        "booking",
        d["booking_id"],
        before={"demand_number": d["demand_number"], "status": d["status"], "total_paise": d["total_demand_paise"]},
        after=after,
        ip=client_ip(request),
    )
    await write_audit(
        user,
        "demand.void",
        "demand",
        demand_id,
        before={"status": d["status"], "total_paise": d["total_demand_paise"]},
        after=after,
        ip=client_ip(request),
    )
    return {
        "ok": True,
        "demand_number": d["demand_number"],
        "udhar_delta_paise": delta,
        "bill_raised_delta_paise": delta,
        "ledger_held_it": delta != 0,
        "balance_after_paise": L.get("balance_paise"),
        "booking_number": (b or {}).get("booking_number"),
    }


@router.post("/{demand_id}/unvoid")
async def unvoid(
    demand_id: str, body: VoidIn, request: Request, user: dict = Depends(require("demands.register.void"))
):
    """REQ-225: restore a voided manual bill (reason + void right + audit). Plan-stage and charge bills stay final."""
    d = await db.demands.find_one({"id": demand_id, "company_id": user["company_id"]}, {"_id": 0})
    if not d:
        raise ApiError(404, "Demand not found", "NOT_FOUND")
    ensure_project_access(user, d["project_id"])
    if not d.get("voided"):
        raise ApiError(409, "This bill is not voided", "NOT_VOIDED")
    if _source(d) != "manual" or (d.get("source") or "manual") != "manual":
        raise ApiError(409, "Only a voided manual bill can be restored — raise a new bill instead", "STATE_FINAL")
    b0 = await db.bookings.find_one({"id": d["booking_id"]}, {"_id": 0})
    if not b0 or b0["status"] != "Active":
        raise ApiError(409, "The booking is not active — the bill cannot be restored", "BOOKING_NOT_ACTIVE")
    udhar_before = (await booking_ledgers(b0))["combined"]["summary"].get("total_udhar_paise", 0)
    ts = now_iso()
    await db.demands.update_one(
        {"id": demand_id},
        {
            "$set": {"voided": False, "status": d.get("status_before_void") or "Raised", "updated_at": ts},
            "$push": {
                "unvoid_history": {
                    "at": ts,
                    "by": user["id"],
                    "by_name": user["name"],
                    "reason": body.reason,
                    "void_reason": d.get("void_reason"),
                }
            },
        },
    )
    await rebuild(d["booking_id"])
    b = await db.bookings.find_one({"id": d["booking_id"]}, {"_id": 0})
    L = (await booking_ledgers(b))["combined"]["summary"]
    delta = L.get("total_udhar_paise", 0) - udhar_before
    ttlcache.invalidate(f"dreg:{user['company_id']}")
    after = {"demand_number": d["demand_number"], "reason": body.reason, "udhar_delta_paise": delta}
    for et, eid in (("booking", d["booking_id"]), ("demand", demand_id)):
        await write_audit(
            user, "demand.unvoid", et, eid, before={"status": "Voided"}, after=after, ip=client_ip(request)
        )
    return {"ok": True, **after, "balance_after_paise": L.get("balance_paise"), "booking_number": b["booking_number"]}


@router.post("/{demand_id}/reminder-sent")
async def reminder_sent(demand_id: str, request: Request, user: dict = Depends(require("demands.register.print"))):
    d = await db.demands.find_one({"id": demand_id, "company_id": user["company_id"]}, {"_id": 0})
    if not d:
        raise ApiError(404, "Demand not found", "NOT_FOUND")
    ensure_project_access(user, d["project_id"])
    ts = now_iso()
    await db.demands.update_one(
        {"id": demand_id},
        {
            "$set": {"reminder_sent_at": ts, "reminder_sent_by": user["id"]},
            "$push": {"reminders": {"at": ts, "by": user["id"], "by_name": user["name"]}},
        },
    )
    ttlcache.invalidate(f"dreg:{user['company_id']}")
    await write_audit(
        user,
        "demand.reminder_sent",
        "demand",
        d["id"],
        after={"demand_number": d["demand_number"]},
        ip=client_ip(request),
    )
    await write_audit(
        user,
        "demand.reminder_sent",
        "booking",
        d["booking_id"],
        after={"demand_number": d["demand_number"]},
        ip=client_ip(request),
    )
    return {"ok": True, "reminder_sent_at": ts}


async def stale_count(user: dict, days: int, project_id: str | None) -> int:
    """Home "Needs attention": the register's `stale_days` filter (same _filter + live-only), counted in Mongo."""
    from services.home_filters import stale_part_paid_match

    q, _, _ = _filter(user, project_id, None, None, None, None, None, None, "raised", None, None, None, False)
    q.update(await stale_part_paid_match(user["company_id"], days))
    await _live_only(q, user["company_id"])
    return await db.demands.count_documents(q)
