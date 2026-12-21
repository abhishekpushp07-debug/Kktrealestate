"""FIN-2 Collections: how much came in, when, how, into which bank? The same rows the classic Collections and
Bank-wise Receipts read: each receipt on its received day (cheque / DD on its clearing day), each reversal (−) on its
reversal day. Cheques in hand and bounced cheques sit on their own lines and are never counted as collected."""

from collections import defaultdict
from datetime import date, timedelta

from db import db
from deps import report_scope_filter
from reports_powerful import base as B
from seed import PAYMENT_MODES
from services import clock
from services import definitions as D

P5_MODE = "CASH"  # the payment mode the app labels "P5 mode"
MODE_ORDER = {c: i for i, (_n, c, _r) in enumerate(PAYMENT_MODES)}  # the masters' display order
BOOKING_KEYS = ("flat_types", "floor_bands", "facing", "customer_type", "sales", "statuses")
CLEARING = ("Cleared", "In hand", "Bounced")
PROJ = {
    "_id": 0,
    **dict.fromkeys(
        [
            "id",
            "receipt_number",
            "booking_id",
            "booking_number",
            "customer_name",
            "project_id",
            "block_id",
            "flat_number",
            "amount_paise",
            "payment_date",
            "payment_mode_code",
            "payment_mode_name",
            "bank_account_name",
            "status",
            "cleared_at",
            "bounced_at",
            "reversal",
            "received_by",
            "received_by_name",
            "allocations",
            "against",
            "payment_category",
        ],
        1,
    ),
}
DEFS = [
    (
        "Collected",
        "Cleared receipts on the day the money was received (a cheque / DD on its clearing day), less reversals.",
    ),
    ("Cheques in hand", "Every cheque / DD not cleared or bounced by the period's last day, whatever its date."),
    ("Bounced", "Cheques that bounced in the period; never counted as collected."),
    ("Home-loan money", "Collected disbursements from the customer's bank."),
]


def period(f: dict) -> tuple[str, str]:
    t = f.get("to_date") or f.get("as_of") or clock.today().isoformat()
    return f.get("from_date") or f"{t[:8]}01", t


async def base_match(user: dict, f: dict, p5: bool = True) -> dict:
    q = {"company_id": user["company_id"], **report_scope_filter(user)}
    if f.get("projects"):
        q["project_id"] = {"$in": f["projects"]}
    if f.get("towers"):
        q["block_id"] = {"$in": f["towers"]}
    if any(f.get(k) for k in BOOKING_KEYS):
        q["booking_id"] = {"$in": [r["id"] for r in await B.bookings(user, f)]}
    if f.get("modes"):
        q["payment_mode_code"] = {"$in": [m for m in f["modes"] if p5 or m != P5_MODE]}
    elif not p5:  # Q-131: an Account-only viewer never sees P5-mode receipts
        q["payment_mode_code"] = {"$ne": P5_MODE}
    if f.get("banks"):
        q["bank_account_name"] = {"$in": [None if b == "Unassigned" else b for b in f["banks"]]}
    if f.get("received_by"):
        q["received_by"] = {"$in": f["received_by"]}
    return q


def _shown(p: dict, p5: bool) -> int:
    if p5:
        return p["amount_paise"]
    parts = D.receipt_parts(p)
    return parts["Account"] + parts["Other"]


def _row(p: dict, day: str, amt: int, kind: str) -> dict:
    cash = p.get("payment_mode_code") == P5_MODE
    bank = "P5 mode" if cash else (p.get("bank_account_name") or "Unassigned")
    mode = "P5 mode" if cash else (p.get("payment_mode_name") or p.get("payment_mode_code") or "—")
    return {
        "id": p["id"],
        "receipt": p.get("receipt_number"),
        "booking_id": p.get("booking_id"),
        "booking": p.get("booking_number"),
        "customer": p.get("customer_name"),
        "flat": p.get("flat_number"),
        "project_id": p.get("project_id"),
        "tower_id": p.get("block_id"),
        "day": day,
        "mode": mode,
        "mode_code": p.get("payment_mode_code"),
        "bank": bank,
        "cash": cash,
        "by": p.get("received_by_name") or "—",
        "amount": amt,
        "kind": kind,
        "k_day": day if kind in ("Cleared", "Reversed") else None,  # day / bank / mode drills = money collected
        "k_bank": bank if kind in ("Cleared", "Reversed") else None,
        "k_mode": p.get("payment_mode_code") if kind in ("Cleared", "Reversed") else None,
        "k_kind": kind,
        "k_flow": "collected" if kind in ("Cleared", "Reversed") else None,
        "_sort": abs(amt),
        "_d": {
            "title": f"{p.get('customer_name') or '—'} · {p.get('flat_number') or ''}",
            "sub": f"{p.get('receipt_number') or ''} · {mode} · {day} · {kind}",
            "link": f"/bookings/{p.get('booking_id')}",
            "figs": [["Amount", amt, "neg" if amt < 0 or kind == "Bounced" else "pos"]],
        },
    }


async def collected(q: dict, fr: str, t: str, p5: bool) -> list[dict]:
    rows = []
    async for p in db.payments.find({**q, **D.received_match(fr, t, {"$in": ["Cleared", "Reversed"]})}, PROJ):
        rows.append(_row(p, D.received_on(p), _shown(p, p5), "Cleared"))
    async for p in db.payments.find({**q, "status": "Reversed", "reversal.at": clock.day_range(fr, t)}, PROJ):
        rows.append(_row(p, clock.day_of(p["reversal"]["at"]), -_shown(p, p5), "Reversed"))
    return [r for r in rows if r["amount"]]


def _fixed(rows: list[dict]) -> list[dict]:
    """ORD1: the detail rows (drills, the xlsx Data sheet) in one fixed order, not the order Mongo returned them."""
    return sorted(rows, key=lambda r: (r["day"], B.uid(r)))


def _sum(rows: list[dict]) -> int:
    return sum(r["amount"] for r in rows)


def _mode_rank(x: dict) -> tuple:
    """TIE2 (REQ-1856): bigger amount first; on a tie more receipts, then the modes' fixed display order."""
    code = x["mode_code"] or ""
    return (-x["amount"], -x["n"], MODE_ORDER.get(code, len(MODE_ORDER)), code)


def _group(rows: list[dict], key) -> dict:
    g = defaultdict(lambda: {"n": 0, "amount": 0})
    for r in rows:
        e = g[key(r)]
        e["n"] += 1 if r["kind"] == "Cleared" else 0
        e["amount"] += r["amount"]
    return g


async def build(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    fr, t = period(f)
    q = await base_match(user, f, p5)
    cl = set(f.get("clearing") or CLEARING)
    rows = await collected(q, fr, t, p5) if "Cleared" in cl else []
    hand = []
    if "In hand" in cl:
        held = await D.cheques_in_hand(q, t)
        full = {
            x["id"]: x async for x in db.payments.find({"id": {"$in": [p["id"] for p in held]}}, PROJ)
        }  # A1-e: one read
        for p in held:
            hand.append(_row(full[p["id"]], p["payment_date"], _shown(full[p["id"]], p5), "In hand"))
    bounced = []
    if "Bounced" in cl:
        async for p in db.payments.find({**q, "status": "Bounced", "bounced_at": clock.day_range(fr, t)}, PROJ):
            bounced.append(_row(p, clock.day_of(p["bounced_at"]), _shown(p, p5), "Bounced"))
    hand, bounced = [r for r in hand if r["amount"]], [r for r in bounced if r["amount"]]
    d0, d1 = date.fromisoformat(fr), date.fromisoformat(t)
    pt, pf = d0 - timedelta(days=1), d0 - timedelta(days=(d1 - d0).days + 1)
    prev_rows = await collected(q, pf.isoformat(), pt.isoformat(), p5) if "Cleared" in cl else []
    for x in prev_rows:
        x.update(k_day=None, k_bank=None, k_mode=None, k_flow="prev")
    prev = _sum(prev_rows)
    total = _sum(rows)
    n = sum(1 for r in rows if r["kind"] == "Cleared")
    days = _group(rows, lambda r: r["day"])
    modes = _group(rows, lambda r: r["mode_code"])
    banks = _group([r for r in rows if not r["cash"]], lambda r: (r["bank"], r["mode"]))
    cash = _sum([r for r in rows if r["cash"]])
    mode_names = {r["mode_code"]: r["mode"] for r in rows + hand + bounced}
    series = defaultdict(lambda: defaultdict(int))
    for r in rows:
        series[r["day"]][r["mode_code"]] += r["amount"]
    hand_bank = _group(hand, lambda r: (r["bank"], r["mode"]))
    totals = {
        "collected": total,
        "prev": prev,
        "receipts": n,
        "avg": total // n if n else 0,
        "in_hand": _sum(hand),
        "in_hand_n": len(hand),
        "bounced": _sum(bounced),
        "bounced_n": len(bounced),
        "loan": _sum([r for r in rows if r["mode_code"] == "LOAN_DISBURSEMENT"]),
        "cash": cash,
        "reversed": _sum([r for r in rows if r["kind"] == "Reversed"]),
    }
    day_rows = [{"day": d, **v} for d, v in sorted(days.items())]
    zero = {"n": 0, "amount": 0}
    bank_rows = [
        {"bank": b, "mode": m, **banks.get((b, m), zero), "in_hand": hand_bank.get((b, m), zero)["amount"]}
        for (b, m) in sorted(set(banks) | {k for k in hand_bank if k[0] != "P5 mode"})
    ]
    mode_rows = sorted(({"mode_code": k, "mode": mode_names.get(k, k), **v} for k, v in modes.items()), key=_mode_rank)
    collected_ids = {r["id"] for r in rows if r["kind"] == "Cleared"}
    ties = [
        {"check": "Σ day-book days = Collected", "a": sum(x["amount"] for x in day_rows), "b": total},
        {
            "check": "Σ banks + P5 mode = Collected" if p5 else "Σ banks = Collected",
            "a": sum(x["amount"] for x in bank_rows) + cash,
            "b": total,
        },
        {"check": "Σ modes = Collected", "a": sum(x["amount"] for x in mode_rows), "b": total},
        {
            "check": "Cheques in hand / bounced are not in Collected",
            "a": len(collected_ids & {r["id"] for r in hand + bounced}),
            "b": 0,
        },
    ]
    for x in ties:
        x["ok"] = x["a"] == x["b"]
    return {
        "code": "FIN-2",
        "name": "Collections",
        "question": "How much came in, when, how, and into which bank?",
        "account_only": not p5,
        "as_of": t,
        "from_date": fr,
        "to_date": t,
        "prev_period": [pf.isoformat(), pt.isoformat()],
        "totals": totals,
        "days": day_rows,
        "series": [{"day": d, **dict(v)} for d, v in sorted(series.items())],
        "modes": mode_rows,
        "banks": bank_rows,
        "receipts": sorted(rows, key=lambda r: (r["day"], r["receipt"] or "", B.uid(r))),
        "in_hand": sorted(hand, key=lambda r: (r["day"], B.uid(r))),
        "bounced": sorted(bounced, key=lambda r: (r["day"], B.uid(r))),
        "ties": ties,
        "ties_ok": all(x["ok"] for x in ties),
        "insights": insights(totals, mode_rows, bank_rows, p5),
        "definitions": [{"term": a, "text": b} for a, b in DEFS],
        "items": [*_fixed(rows), *_fixed(hand), *_fixed(bounced), *_fixed(prev_rows)],
    }


def insights(t: dict, modes: list[dict], banks: list[dict], p5: bool) -> list[str]:
    from reports_powerful.fin1 import _cr, _pct

    if not t["receipts"] and not t["in_hand_n"] and not t["bounced_n"]:
        return ["No receipts match these filters in this period."]
    out = [f"{_cr(t['collected'])} came in across {t['receipts']} receipts (average {_cr(t['avg'])})."]
    if t["prev"]:
        ch = t["collected"] - t["prev"]
        out.append(f"That is {'▲' if ch >= 0 else '▼'} {_cr(abs(ch))} against the previous period ({_cr(t['prev'])}).")
    if modes:
        out.append(f"{modes[0]['mode']} brought the most: {_pct(modes[0]['amount'], t['collected'] or 1, 0)}.")
    if t["in_hand_n"]:
        out.append(f"{t['in_hand_n']} cheques worth {_cr(t['in_hand'])} are in hand — not collected until they clear.")
    if t["bounced_n"]:
        out.append(f"{t['bounced_n']} cheques worth {_cr(t['bounced'])} bounced in the period.")
    if not p5:
        out.append("You see the Account share only.")
    return out
