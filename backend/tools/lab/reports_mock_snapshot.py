"""Phase A step 1: read-only snapshot of preview demo data for the review-only reports mock-up gallery.
Writes frontend/public/review/reports-plan/data.js and the FIN-1 ledger tie-out proof. Never writes to the DB."""

import json
import os
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

import requests
from dotenv import load_dotenv
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _env import DEMO_PASSWORD

load_dotenv("/app/backend/.env")
IST = timezone(timedelta(hours=5, minutes=30))
OUT = "/app/frontend/public/review/reports-plan/data.js"
PROOF = "/app/memory/qa/phase-a/fin1_tieout.md"
LIVE = ["Active", "Completed"]
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
CID = db.companies.find_one({}, {"id": 1})["id"]
TODAY = datetime.now(IST).date()
NOW = datetime.now(IST).strftime("%d %b %Y, %H:%M IST")


def ym(d):
    return d[:7]


def months_back(n):
    y, m = TODAY.year, TODAY.month
    out = []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out[::-1]


def months_fwd(n):
    y, m = TODAY.year, TODAY.month
    out = []
    for _ in range(n):
        m += 1
        if m == 13:
            y, m = y + 1, 1
        out.append(f"{y:04d}-{m:02d}")
    return out


projects = {p["id"]: p for p in db.projects.find({"company_id": CID}, {"_id": 0, "id": 1, "code": 1, "name": 1})}
blocks = {b["id"]: b for b in db.blocks.find({"company_id": CID}, {"_id": 0})}
bookings = list(db.bookings.find({"company_id": CID, "status": {"$in": LIVE}}, {"_id": 0}))
bk_by_id = {b["id"]: b for b in bookings}


def tower(b):
    blk = blocks.get(b["block_id"], {})
    return f"{projects[b['project_id']]['code']} · {blk.get('name', '?')}"


# ---------- FIN-1 Money Position ----------
def fin1():
    rows, ledger_sum = [], {"udhar": 0, "jama": 0}
    ledger_month = {m: {"udhar": 0, "jama": 0} for m in months_back(12)}
    for b in bookings:
        s = b.get("summary") or {}
        oc_total = sum((ln.get("total_paise") or 0) for ln in (b.get("other_charges") or []))
        deal = (b.get("agreement_value_paise") or 0) + oc_total
        billed = s.get("total_udhar_paise", 0)
        wv = s.get("waived_paise", 0)
        rec = s.get("total_jama_paise", 0) - wv
        bal = rec + wv - billed
        rows.append(
            {
                "tower": tower(b),
                "booking": b["booking_number"],
                "customer": b.get("customer_name"),
                "flat": (b.get("flat_snapshot") or {}).get("flat_number"),
                "deal": deal,
                "billed": billed,
                "received": rec,
                "p5": s.get("cash_jama_paise", 0) - s.get("cash_waived_paise", 0),
                "account": s.get("account_jama_paise", 0) - s.get("account_waived_paise", 0),
                "other": s.get("other_jama_paise", 0),
                "waived": wv,
                "due": max(-bal, 0),
                "advance": max(bal, 0),
                "notbilled": max(deal - billed, 0),
            }
        )
    for e in db.ledger_entries.find(
        {"booking_id": {"$in": list(bk_by_id)}}, {"udhar_paise": 1, "jama_paise": 1, "date": 1}
    ):
        ledger_sum["udhar"] += e.get("udhar_paise") or 0
        ledger_sum["jama"] += e.get("jama_paise") or 0
        m = ym(e.get("date") or "")
        if m in ledger_month:
            ledger_month[m]["udhar"] += e.get("udhar_paise") or 0
            ledger_month[m]["jama"] += e.get("jama_paise") or 0
    loans = Counter()
    for pm in db.payments.find(
        {"booking_id": {"$in": list(bk_by_id)}, "status": "Cleared", "payment_mode_code": "LOAN_DISBURSEMENT"},
        {"booking_id": 1, "amount_paise": 1},
    ):
        loans[pm["booking_id"]] += pm["amount_paise"]
    for r, b in zip(rows, bookings):
        r["loan"] = loans.get(b["id"], 0)
        r["project"] = projects[b["project_id"]]["name"]
    keys = ["deal", "billed", "received", "p5", "account", "other", "waived", "due", "advance", "notbilled", "loan"]
    tot = {k: sum(r[k] for r in rows) for k in keys}
    towers = defaultdict(lambda: {k: 0 for k in keys} | {"n": 0})
    for r in rows:
        t = towers[r["tower"]]
        t["n"] += 1
        t["project"] = r["project"]
        for k in keys:
            t[k] += r[k]
    refunds_owed = sum(
        (r.get("amount_total_paise") or r.get("amount_paise") or 0)
        for r in db.refunds.find({"company_id": CID, "status": {"$nin": ["Paid", "Forfeited"]}})
    )
    return {
        "rows": rows,
        "totals": tot,
        "towers": [{"tower": k, **v} for k, v in sorted(towers.items())],
        "refunds_owed": refunds_owed,
        "ledger": ledger_sum,
        "ledger_month": ledger_month,
        "new30": sum(1 for b in bookings if (b.get("booking_date") or "") >= (TODAY - timedelta(days=30)).isoformat()),
        "prev30": sum(
            1
            for b in bookings
            if (TODAY - timedelta(days=60)).isoformat()
            <= (b.get("booking_date") or "")
            < (TODAY - timedelta(days=30)).isoformat()
        ),
        "bookings": len(rows),
    }


# ---------- FIN-2 Collections ----------
def fin2():
    mb = months_back(12)
    pays = list(
        db.payments.find(
            {"company_id": CID, "status": {"$in": ["Cleared", "Pending"]}, "payment_date": {"$gte": mb[0] + "-01"}},
            {"_id": 0},
        )
    )
    cleared = [p for p in pays if p["status"] == "Cleared"]
    by_m = {m: Counter() for m in mb}
    for p in cleared:
        by_m[ym(p["payment_date"])][p["payment_mode_code"]] += p["amount_paise"]
    modes = Counter()
    banks = Counter()
    payers = Counter()
    for p in cleared:
        modes[p["payment_mode_code"]] += p["amount_paise"]
        banks[p.get("bank_account_name") or ("Cash in hand" if p["payment_mode_code"] == "CASH" else "No bank")] += p[
            "amount_paise"
        ]
        payers[p["customer_name"]] += p["amount_paise"]
    total = sum(modes.values())
    last, prev = mb[-1], mb[-2]
    reg = sorted(cleared, key=lambda p: (p["payment_date"], p["receipt_number"]), reverse=True)[:12]
    in_hand = [p for p in pays if p["status"] == "Pending" and p["payment_mode_code"] in ("CHEQUE", "DD")]
    return {
        "months": mb,
        "by_month": [{"m": m, **dict(by_m[m])} for m in mb],
        "modes": dict(modes),
        "banks": dict(banks.most_common()),
        "top_payers": payers.most_common(10),
        "total": total,
        "count": len(cleared),
        "this_month": sum(by_m[last].values()),
        "last_month": sum(by_m[prev].values()),
        "cheques_in_hand": sum(p["amount_paise"] for p in in_hand),
        "cheques_in_hand_n": len(in_hand),
        "loan": modes.get("LOAN_DISBURSEMENT", 0),
        "register": [
            {
                "no": p["receipt_number"],
                "date": p["payment_date"],
                "customer": p["customer_name"],
                "flat": p.get("flat_number"),
                "mode": p["payment_mode_name"],
                "bank": p.get("bank_account_name") or "—",
                "share": p.get("payment_category"),
                "amt": p["amount_paise"],
            }
            for p in reg
        ],
    }


# ---------- FIN-3 Dues & Ageing ----------
def band(days):
    return "0–30" if days <= 30 else "31–60" if days <= 60 else "61–90" if days <= 90 else "90+"


def fin3():
    dem = list(
        db.demands.find(
            {
                "company_id": CID,
                "booking_id": {"$in": list(bk_by_id)},
                "voided": {"$ne": True},
                "status": {"$in": ["Open", "Partially Paid"]},
            },
            {"_id": 0},
        )
    )
    per_tower = defaultdict(Counter)
    per_bk = defaultdict(lambda: {"due": 0, "overdue": 0, "oldest": None, "n": 0})
    for d in dem:
        out = (d.get("total_demand_paise") or 0) - (d.get("paid_paise") or 0)
        if out <= 0:
            continue
        b = bk_by_id[d["booking_id"]]
        days = (TODAY - date.fromisoformat(d["due_date"])).days
        per_tower[tower(b)][band(max(days, 0)) if days > 0 else "Not yet due"] += out
        x = per_bk[d["booking_id"]]
        x["due"] += out
        x["n"] += 1
        if days > 0:
            x["overdue"] += out
            x["oldest"] = max(x["oldest"] or 0, days)
    trend = []
    for m in months_back(6):
        y, mm = int(m[:4]), int(m[5:])
        end = (date(y + (mm == 12), mm % 12 + 1, 1) - timedelta(days=1)).isoformat()
        trend.append({"m": m, "v": 0})
        for d in dem:
            if d["due_date"] <= end and d["due_date"] < TODAY.isoformat():
                trend[-1]["v"] += max((d.get("total_demand_paise") or 0) - (d.get("paid_paise") or 0), 0)
    debtors = []
    for bid, x in per_bk.items():
        b = bk_by_id[bid]
        debtors.append(
            {
                "customer": b.get("customer_name"),
                "flat": (b.get("flat_snapshot") or {}).get("flat_number"),
                "tower": tower(b),
                "due": x["due"],
                "overdue": x["overdue"],
                "oldest": x["oldest"] or 0,
                "phone": (b.get("customer_phone") or "")[:-4] + "XXXX",
                "last_paid": ((b.get("summary") or {}).get("last_payment_at") or "")[:10],
            }
        )
    debtors.sort(key=lambda r: -r["due"])
    return {
        "towers": [{"tower": k, **dict(v)} for k, v in sorted(per_tower.items())],
        "trend": trend,
        "debtors": debtors,
        "oc_due": sum(max((bk_by_id[b].get("summary") or {}).get("other_charges_due_paise", 0), 0) for b in per_bk),
        "total_due": sum(r["due"] for r in debtors),
        "overdue": sum(r["overdue"] for r in debtors),
        "d90": sum(v.get("90+", 0) for v in per_tower.values()),
        "customers_overdue": sum(1 for r in debtors if r["overdue"] > 0),
        "avg_late": round(
            sum(r["oldest"] for r in debtors if r["overdue"]) / max(1, sum(1 for r in debtors if r["overdue"]))
        ),
    }


# ---------- FIN-4 GST Register ----------
def fin4():
    mb = months_back(12)
    by_m = {m: {"taxable": 0, "gst": 0} for m in mb}
    rates = Counter()
    for b in bookings:
        for ln in b.get("other_charges") or []:
            if not ln.get("gst_percent"):
                continue
            for h in ln.get("demand_history") or []:
                m = ym(h["bill_day"])
                if m in by_m:
                    by_m[m]["gst"] += h["paise"]
                    rates[f"{ln['gst_percent']:g} %"] += h["paise"]
    invs = list(
        db.demands.find(
            {
                "company_id": CID,
                "booking_id": {"$in": list(bk_by_id)},
                "voided": {"$ne": True},
                "demand_date": {"$gte": mb[0] + "-01"},
                "account_demand_paise": {"$gt": 0},
            },
            {"_id": 0},
        ).sort("demand_date", -1)
    )
    for d in invs:
        by_m[ym(d["demand_date"])]["taxable"] += d["account_demand_paise"]
    skips = db.number_skips.count_documents({"company_id": CID, "series": {"$ne": "receipt"}})
    skip_series = Counter(s.get("series") or "?" for s in db.number_skips.find({"company_id": CID}, {"series": 1}))
    gst = sum(v["gst"] for v in by_m.values())
    return {
        "months": [{"m": m, **v} for m, v in by_m.items()],
        "taxable": sum(v["taxable"] for v in by_m.values()),
        "gst": gst,
        "cgst": gst // 2,
        "sgst": gst - gst // 2,
        "invoices": len(invs),
        "rates": dict(rates),
        "skips": skips,
        "skip_series": dict(skip_series.most_common()),
        "register": [
            {
                "no": d["demand_number"],
                "date": d["demand_date"],
                "customer": bk_by_id[d["booking_id"]].get("customer_name"),
                "flat": (bk_by_id[d["booking_id"]].get("flat_snapshot") or {}).get("flat_number"),
                "taxable": d["account_demand_paise"],
            }
            for d in invs[:10]
        ],
    }


# ---------- FIN-5 Cash-flow forecast ----------
def fin5(f1):
    mf = months_fwd(12)
    due = {m: 0 for m in mf}
    exp = {m: 0 for m in mf}
    beyond = 0
    already = 0
    per_proj = defaultdict(lambda: {m: 0 for m in mf})
    for r, b in zip(f1["rows"], bookings):
        already += r["due"]
        code = projects[b["project_id"]]["code"]
        due[mf[0]] += r["due"]
        per_proj[code][mf[0]] += r["due"]
        rem = r["notbilled"]
        step = max((b.get("agreement_value_paise") or 0) // 10, 1)
        i = 1
        while rem > 0:
            amt = min(step, rem)
            if i < 12:
                exp[mf[i]] += amt
                per_proj[code][mf[i]] += amt
            else:
                beyond += amt
            rem -= amt
            i += 2
    return {
        "months": [{"m": m, "due": due[m], "exp": exp[m]} for m in mf],
        "already": already,
        "expected12": sum(exp.values()),
        "beyond": beyond,
        "per_project": {k: [v[m] for m in mf] for k, v in per_proj.items()},
        "next30": due[mf[0]] + exp[mf[0]],
        "next90": sum(due[m] + exp[m] for m in mf[:3]),
        "next365": sum(due[m] + exp[m] for m in mf),
        "agr_pending": sum(1 for b in bookings if not (b.get("agreement_revisions") or [])),
    }


# ---------- CUS-1 ----------
def cus1(f1):
    pick = max(f1["rows"], key=lambda r: (r["due"] > 0, r["billed"]))
    b = next(x for x in bookings if x["booking_number"] == pick["booking"])
    ents = list(db.ledger_entries.find({"booking_id": b["id"]}, {"_id": 0}).sort("seq", 1))
    lines = [
        {
            "date": e["date"],
            "type": e["type"],
            "note": e.get("note") or e.get("ref"),
            "udhar": e.get("udhar_paise") or 0,
            "jama": e.get("jama_paise") or 0,
            "bal": e.get("balance_paise") or 0,
        }
        for e in ents
    ]
    custs = Counter()
    for r in f1["rows"]:
        custs[r["customer"]] += 1
    s = b.get("summary") or {}
    return {
        "customer": pick["customer"],
        "booking": pick,
        "phone": (b.get("customer_phone") or "")[:-4] + "XXXX",
        "plan_pct": b.get("raised_percent") or 0,
        "constr_pct": b.get("construction_percent") or 0,
        "p5_due": s.get("cash_due_paise", 0),
        "acct_due": s.get("account_due_paise", 0),
        "p5_paid": s.get("cash_paid_paise", 0),
        "acct_paid": s.get("account_paid_paise", 0),
        "oc_due": s.get("other_charges_due_paise", 0),
        "oc_paid": s.get("other_charges_paid_paise", 0),
        "lines": lines,
        "customers": len(custs),
        "active": len(f1["rows"]),
        "advance_holders": sum(1 for r in f1["rows"] if r["advance"] > 0),
        "family": db.family_members.count_documents({"company_id": CID}),
        "directory": sorted(f1["rows"], key=lambda r: -r["due"])[:8],
    }


# ---------- INV-1 ----------
def inv1():
    fl = list(
        db.flats.find(
            {"company_id": CID, "is_active": {"$ne": False}},
            {
                "_id": 0,
                "flat_number": 1,
                "block_id": 1,
                "project_id": 1,
                "floor": 1,
                "status": 1,
                "flat_type_code": 1,
                "areas_snapshot": 1,
                "allocation_category_code": 1,
                "position": 1,
            },
        )
    )
    board = defaultdict(lambda: defaultdict(list))
    cnt = Counter()
    tw = defaultdict(Counter)
    for f in fl:
        st = (
            "Landowner"
            if f.get("allocation_category_code") == "LANDOWNER" and f["status"] == "Available"
            else f["status"]
        )
        cnt[st] += 1
        tname = f"{projects[f['project_id']]['code']} · {blocks.get(f['block_id'], {}).get('name', '?')}"
        tw[tname][st] += 1
        sba = next(
            (a["value_sqft"] for a in (f.get("areas_snapshot") or []) if a["area_type_code"] == "SUPER_BUILTUP"), None
        )
        board[tname][f.get("floor") or 0].append(
            {
                "n": f["flat_number"],
                "s": st,
                "t": (f.get("flat_type_code") or "")[:4],
                "a": sba,
                "p": f.get("position") or 0,
            }
        )
    out = []
    for t in sorted(board):
        floors = [
            {"floor": fl_, "flats": sorted(v, key=lambda x: (x["p"], x["n"]))}
            for fl_, v in sorted(board[t].items(), reverse=True)
        ]
        out.append({"tower": t, "floors": floors})
    return {"board": out, "counts": dict(cnt), "total": len(fl), "towers": {k: dict(v) for k, v in sorted(tw.items())}}


# ---------- PRJ-2 ----------
def prj2(f1):
    t = defaultdict(lambda: {"constr": 0, "billed_pct": [], "n": 0, "unbilled": 0, "unbilled_n": 0, "billed": 0})
    for r, b in zip(f1["rows"], bookings):
        x = t[r["tower"]]
        c = b.get("construction_percent") or 0
        rp = b.get("raised_percent") or 0
        x["constr"] = max(x["constr"], c)
        x["billed_pct"].append(rp)
        x["n"] += 1
        x["billed"] += r["billed"]
        rule = (
            (b.get("billing_rule") or {}).get("mode")
            if isinstance(b.get("billing_rule"), dict)
            else b.get("billing_rule")
        )
        if rule and rule != "proportional":
            x["special"] = x.get("special", 0) + 1
            x["special_levels"] = sorted(set(x.get("special_levels", [])) | {rp})
        if rp < c:
            x["unbilled_n"] += 1
            x["unbilled"] += round((b.get("agreement_value_paise") or 0) * (c - rp) / 100)
    rows = []
    for k, x in sorted(t.items()):
        rows.append(
            {
                "tower": k,
                "constr": x["constr"],
                "billed_pct": round(sum(x["billed_pct"]) / x["n"], 1),
                "n": x["n"],
                "unbilled": x["unbilled"],
                "unbilled_n": x["unbilled_n"],
                "billed": x["billed"],
                "special": x.get("special", 0),
                "special_levels": x.get("special_levels", []),
            }
        )
    stages = []
    for blk in blocks.values():
        for st in blk.get("construction_stages") or []:
            if isinstance(st, dict) and st.get("completed_at"):
                stages.append(
                    {
                        "tower": f"{projects[blk['project_id']]['code']} · {blk['name']}",
                        "stage": st.get("name"),
                        "on": (st.get("completed_at") or "")[:10],
                    }
                )
    stages.sort(key=lambda s: s["on"], reverse=True)
    return {
        "rows": rows,
        "stages": stages[:10],
        "done": len(stages),
        "done30": sum(1 for s in stages if s["on"] >= (TODAY - timedelta(days=30)).isoformat()),
    }


# ---------- ENQ-1 ----------
def enq1():
    order = ["New", "Contacted", "Site Visit Scheduled", "Site Visit Done", "Negotiation", "Converted"]
    leads = list(
        db.leads.find(
            {"company_id": CID},
            {"_id": 0, "status": 1, "stage_history": 1, "source": 1, "project_id": 1, "created_at": 1},
        )
    )
    reached = Counter()
    lost = 0
    by_proj = defaultdict(Counter)
    src = Counter()
    src_booked = Counter()
    src_visit = Counter()
    for ld in leads:
        seen = {h["status"] for h in ld.get("stage_history") or []} | {ld["status"], "New"}
        top = max((order.index(s) for s in seen if s in order), default=0)
        for i in range(top + 1):
            reached[order[i]] += 1
            by_proj[projects.get(ld.get("project_id"), {}).get("code", "—")][order[i]] += 1
        lost += ld["status"] == "Lost"
        src[ld.get("source") or "—"] += 1
        src_booked[ld.get("source") or "—"] += ld["status"] == "Converted"
        src_visit[ld.get("source") or "—"] += top >= 3
    half = (TODAY - timedelta(days=90)).isoformat()
    cur = [ld for ld in leads if (ld.get("created_at") or "") >= half]
    prv = [ld for ld in leads if (TODAY - timedelta(days=180)).isoformat() <= (ld.get("created_at") or "") < half]
    return {
        "steps": [{"s": s, "n": reached[s]} for s in order],
        "lost": lost,
        "total": len(leads),
        "by_project": {k: [v[s] for s in order] for k, v in by_proj.items()},
        "sources": dict(src.most_common()),
        "src_booked": dict(src_booked),
        "src_visit": dict(src_visit),
        "this_q": len(cur),
        "last_q": len(prv),
        "this_q_booked": sum(1 for ld in cur if ld["status"] == "Converted"),
        "last_q_booked": sum(1 for ld in prv if ld["status"] == "Converted"),
    }


# Royal jewel palette: name, crest gradient (g1, g2), ring, running-border triad, card tint, text-safe accent
JEWELS = [
    ("Emerald", "#0b5d40", "#127a55", "#8fe3bb", ["#2fa865", "#d9b45a", "#0b5d40"], "#eef7f2", "#0b6b47"),
    ("Sapphire", "#143b8c", "#2350b8", "#a9c6ff", ["#2f6fe4", "#c9d2de", "#143b8c"], "#eef2fb", "#1d4fb8"),
    ("Amethyst", "#4b2a8a", "#6340ab", "#d3bfff", ["#8a63d2", "#e2c7ff", "#4b2a8a"], "#f4effb", "#5b37a3"),
    ("Ruby", "#8e1630", "#ab1f3d", "#ffb8c5", ["#e0475b", "#f3d58c", "#8e1630"], "#fcf0f2", "#9e1a36"),
    ("Topaz", "#7d4704", "#9a5a08", "#ffd28a", ["#e29a2a", "#f0dcaa", "#7d4704"], "#fbf4e6", "#7d4704"),
    ("Royal Teal", "#0a5a60", "#0e737a", "#8fe6ea", ["#1fb5c9", "#efe7d6", "#0a5a60"], "#ecf6f6", "#0b6a70"),
    ("Rose-gold", "#86453a", "#9c5747", "#f6c6b6", ["#e2a790", "#f3d58c", "#86453a"], "#fbf2ee", "#86453a"),
    ("Indigo", "#2a2d78", "#3a40a0", "#bcc0ff", ["#5b62d6", "#c9cbf2", "#2a2d78"], "#f0f0fa", "#343a96"),
    ("Copper", "#743810", "#8f4818", "#f3bb8e", ["#c8733a", "#f0d2b0", "#743810"], "#faf1e9", "#743810"),
    ("Jade", "#2f5e1c", "#3f7427", "#c6eaa9", ["#6fae45", "#dcefc9", "#2f5e1c"], "#f1f7ec", "#2f6a1f"),
    ("Burgundy", "#561229", "#701a38", "#f0aac2", ["#a83a5e", "#e8c3cf", "#561229"], "#f9eff3", "#6e1a3a"),
    ("Champagne-gold", "#634b12", "#7d5f1a", "#f3d58c", ["#d9b45a", "#fff1c9", "#634b12"], "#fbf7e8", "#634b12"),
]
PROJECT_PICK = ["Champagne-gold", "Sapphire", "Burgundy", "Jade"]
TOWER_ORDER = [
    "Emerald",
    "Amethyst",
    "Topaz",
    "Royal Teal",
    "Ruby",
    "Indigo",
    "Copper",
    "Rose-gold",
    "Sapphire",
    "Jade",
    "Champagne-gold",
    "Burgundy",
]
MEANING = {"received": "#146c47", "due": "#c0392b", "notbilled": "#8a93a3"}


def _lum(h):
    c = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def theme_map():
    """Fixed, documented mapping: projects by code order -> PROJECT_PICK; towers by (project code, tower order)
    -> next unused TOWER_ORDER theme that differs from its project's theme."""
    codes = sorted(projects.values(), key=lambda p: p["code"])
    pmap = {p["code"]: PROJECT_PICK[i % len(PROJECT_PICK)] for i, p in enumerate(codes)}
    blks = sorted(blocks.values(), key=lambda b: (projects[b["project_id"]]["code"], b.get("position") or 0, b["name"]))
    for off in range(len(TOWER_ORDER)):
        order, used, tmap = TOWER_ORDER[off:] + TOWER_ORDER[:off], set(), {}
        for b in blks:
            code = projects[b["project_id"]]["code"]
            pick = next((t for t in order if t not in used and t != pmap[code]), None)
            if pick is None:
                break
            used.add(pick)
            tmap[f"{code} · {b['name']}"] = pick
        else:
            return pmap, tmap
    raise SystemExit("no theme assignment")


def jewel_data():
    pmap, tmap = theme_map()
    js = []
    for n, g1, g2, ring, triad, tint, acc in JEWELS:
        js.append(
            {
                "name": n,
                "g1": g1,
                "g2": g2,
                "ring": ring,
                "triad": triad,
                "tint": tint,
                "acc": acc,
                "cr": {
                    "white_on_g1": contrast("#ffffff", g1),
                    "white_on_g2": contrast("#ffffff", g2),
                    "accent_on_tint": contrast(acc, tint),
                    "due_on_tint": contrast(MEANING["due"], tint),
                    "received_on_tint": contrast(MEANING["received"], tint),
                    "due_on_white": contrast(MEANING["due"], "#ffffff"),
                },
            }
        )
    return {"jewels": js, "projects": pmap, "towers": tmap, "meaning": MEANING}


def api_tie(f1):
    with open("/app/frontend/.env") as fh:
        base = fh.read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/") + "/api"
    hdr = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}
    tok = requests.post(
        f"{base}/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD}, headers=hdr, timeout=30
    ).json()["access_token"]
    g = {"bill_raised_paise": 0, "received_paise": 0, "balance_signed_paise": 0}
    per = {}
    for pid, p in projects.items():
        r = requests.get(
            f"{base}/reports/project-statement",
            params={"project_id": pid},
            headers={"Authorization": f"Bearer {tok}"},
            timeout=60,
        ).json()
        gr = r.get("grand") or r.get("totals") or {}
        per[p["code"]] = {k: gr.get(k, 0) for k in g}
        for k in g:
            g[k] += gr.get(k, 0)
    cs = requests.post(
        f"{base}/universal/reports/company-summary",
        json={"filters": {}},
        headers={"Authorization": f"Bearer {tok}"},
        timeout=60,
    ).json()
    return g, per, base, {"rows": cs["towers"]["rows"], "total": cs["towers"]["total"], "scope": cs["scope"]}


def rs(p):
    return f"₹{p / 100:,.2f}"


def main():
    f1 = fin1()
    data = {
        "as_of": NOW,
        "company": "KKT Constructions",
        "FIN1": f1 | {"rows": sorted(f1["rows"], key=lambda r: -r["due"])[:10]},
        "FIN2": fin2(),
        "FIN3": fin3(),
        "FIN4": fin4(),
        "FIN5": fin5(f1),
        "CUS1": cus1(f1),
        "INV1": inv1(),
        "PRJ2": prj2(f1),
        "ENQ1": enq1(),
        "projects": {p["code"]: p["name"] for p in projects.values()},
        "THEMES": jewel_data(),
    }
    data["FIN3"]["fin1_due"] = f1["totals"]["due"]
    g, per, base, data["CS"] = api_tie(f1)
    t, L = f1["totals"], f1["ledger"]
    checks = [
        ("Bills raised = Σ ledger Udhar", t["billed"], L["udhar"]),
        ("Received + Waived = Σ ledger Jama", t["received"] + t["waived"], L["jama"]),
        ("Bills raised = project-statement API grand Bill raised (all projects)", t["billed"], g["bill_raised_paise"]),
        ("Received = project-statement API grand Received", t["received"], g["received_paise"]),
        ("Advance − Due = project-statement API grand Balance", t["advance"] - t["due"], g["balance_signed_paise"]),
        (
            "Billed = Received + Waived + Due − Advance (waterfall closes)",
            t["billed"],
            t["received"] + t["waived"] + t["due"] - t["advance"],
        ),
        ("Received = P5 + Account + Other charges (donut closes)", t["received"], t["p5"] + t["account"] + t["other"]),
        ("Σ tower rows = totals (Billed)", sum(x["billed"] for x in f1["towers"]), t["billed"]),
    ]
    data["tie"] = [{"check": c, "a": a, "b": b, "ok": a == b} for c, a, b in checks]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write("/* Mock-up with preview demo data — not live. Read-only snapshot " + NOW + " */\nwindow.DATA=")
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write(";\n")
    os.makedirs(os.path.dirname(PROOF), exist_ok=True)
    with open(PROOF, "w") as fh:
        fh.write(
            f"# FIN-1 Money Position — ledger tie-out ({NOW})\n\nSource: read-only snapshot of {base} · {f1['bookings']} live bookings.\n\n"
        )
        fh.write("| Check | FIN-1 mock-up | Ledger / API | Result |\n|---|---|---|---|\n")
        fh.writelines(
            f"| {c} | {rs(a)} | {rs(b)} | {'TIES ✓' if a == b else 'DIFF ' + rs(a - b)} |\n" for c, a, b in checks
        )
        fh.write("\nPer project (project-statement API): " + json.dumps(per) + "\n")
    for c, a, b in checks:
        print(("OK  " if a == b else "BAD ") + c, rs(a), rs(b))
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
