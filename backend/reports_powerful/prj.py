"""A4 PRJ-1…5 Powerful Projects. Read-only. Money comes from FIN-1 (ledger summaries) and, for instalments, ONLY from
the dues engine's own state: dues_engine.schedule() (the 3O/3A rule preview for not-yet-billed rows) and
dues_engine._raised_state() (billed, absorbed, reached-and-billed-with-next). Nothing is re-implemented here."""

from collections import defaultdict
from datetime import date, timedelta

from db import db
from deps import report_scope_filter
from reports_powerful import base as B
from reports_powerful import fin1
from reports_powerful import inv as INV
from services import billing_rule as BR
from services import clock
from services import dues_engine as DE

STAGE_TRIGGERS = ("ON_STAGE", "ON_POSSESSION")
NOSCHED = "Not yet scheduled — no planned date"
SOLD = ("Booked", "Sold")


def inr(p: int) -> str:
    return f"₹{p / 1e9:,.2f} Cr" if abs(p) >= 1e9 else f"₹{p / 1e7:,.2f} L" if abs(p) >= 1e7 else f"₹{p / 100:,.0f}"


def _shell(code, name, q, user, defs, **kw):
    return INV._shell(code, name, q, user, defs, **kw)


async def _towers(user: dict, f: dict) -> dict:
    q = {"company_id": user["company_id"], "is_active": {"$ne": False}, **report_scope_filter(user)}
    if f.get("projects"):
        q["project_id"] = {"$in": f["projects"]}
    if f.get("towers"):
        q["id"] = {"$in": f["towers"]}
    lk = await B.lookups(user["company_id"])
    out = {}
    async for b in db.blocks.find(q, {"_id": 0, "id": 1, "name": 1, "project_id": 1, "construction_stages": 1}):
        st = sorted(b.get("construction_stages") or [], key=lambda s: s["seq"])
        done = sum(1 for s in st if s.get("status") == "Completed")
        out[b["id"]] = {"tower_id": b["id"], "tower": (b.get("name") or "").strip(), "project_id": b["project_id"],
                        "project": lk["projects"].get(b["project_id"], {}).get("name", "—"), "stages": st,
                        "done": done, "n_stages": len(st), "construction_pct": round(100 * done / len(st), 1) if st else 0,
                        "next": next((s for s in st if s.get("status") != "Completed"), None)}  # fmt: skip
    return out


async def instalments(user: dict, f: dict, towers: dict) -> list[dict]:
    """Every stage-triggered instalment of every live booking in the filters, in the engine's own state:
    billed (raised, absorbed or reached-and-billed-with-next) · unbilled (stage Completed, not raised) · pending."""
    p5 = B.sees_p5(user)
    ids = [r["id"] for r in await B.bookings(user, f) if r["block_id"] in towers]
    out = []
    for i in range(0, len(ids), 500):
        chunk = ids[i : i + 500]
        dem = defaultdict(list)
        async for d in db.demands.find({"booking_id": {"$in": chunk}}, {"_id": 0}):
            dem[d["booking_id"]].append(d)
        async for bk in db.bookings.find({"id": {"$in": chunk}}, {"_id": 0, "money_snapshot": 0}):
            t = towers[bk["block_id"]]
            stages = {s["stage_id"]: s for s in t["stages"]}
            rows = {r["seq"]: r for r in DE.schedule(bk, {"construction_stages": t["stages"]}, dem[bk["id"]])}
            raised, _, _ = await DE._raised_state(bk, [d for d in dem[bk["id"]] if not d.get("voided")])
            agreed = BR.is_agreed(bk)
            for ins in (bk.get("payment_plan_snapshot") or {}).get("installments") or []:
                sid = ins.get("trigger_stage_id")
                if ins.get("trigger_type") not in STAGE_TRIGGERS or sid not in stages:
                    continue
                r, s = rows[ins["seq"]], stages[sid]
                state = (
                    "billed" if ins["seq"] in raised else "unbilled" if s.get("status") == "Completed" else "pending"
                )
                acct, cash = r["account_expected_paise"], r["cash_expected_paise"]
                out.append({"booking_id": bk["id"], "booking": bk["booking_number"], "customer": bk.get("customer_name"),
                            "flat": (bk.get("flat_snapshot") or {}).get("flat_number"), "seq": ins["seq"],
                            "instalment": ins["name"], "stage_id": sid, "stage": s["name"], "stage_seq": s["seq"],
                            "tower_id": t["tower_id"], "tower": t["tower"], "project_id": t["project_id"],
                            "project": t["project"], "state": state, "agreed": agreed,
                            "amount": acct + cash if p5 else acct, "account": acct, **({"p5": cash} if p5 else {})})  # fmt: skip
    return out


def _sold(flats: list) -> dict:
    agg = defaultdict(lambda: {"units": 0, "sold": 0, "area_sold": 0})
    for r in flats:
        a = agg[r["tower_id"]]
        a["units"] += 1
        if r["status"] in SOLD:
            a["sold"] += 1
            a["area_sold"] += r.get("area") or 0
    return agg


def _pct(a, b):
    return round(100 * a / b, 1) if b else 0


async def _measures(user: dict, f: dict):
    """PRJ-1/PRJ-4 per-tower measures: money = FIN-1 towers, units = INV-1 flats, construction = stage counts."""
    p5 = B.sees_p5(user)
    towers = await _towers(user, f)
    money = {t["tower_id"]: t for t in (await fin1.build(user, f))["towers"]}
    sold = _sold(await INV._flats(user, f))
    rows = []
    for tid, t in towers.items():
        m, s = money.get(tid, {}), sold.get(tid, {"units": 0, "sold": 0, "area_sold": 0})
        r = {k: t[k] for k in ("tower_id", "tower", "project_id", "project", "construction_pct", "done", "n_stages")}
        r |= {"units": s["units"], "sold": s["sold"], "sold_pct": _pct(s["sold"], s["units"]),
              "value_sold": m.get("deal", 0), "billed": m.get("billed", 0), "received": m.get("received", 0),
              "due": m.get("due", 0), "collected_pct": _pct(m.get("received", 0), m.get("billed", 0)),
              "next_stage": (t["next"] or {}).get("name") or "All stages done"}  # fmt: skip
        if p5:
            r["avg_rate"] = round(m.get("deal", 0) / s["area_sold"]) if s["area_sold"] else 0
        rows.append(r)
    return towers, sorted(rows, key=lambda r: (r["project"], r["tower"])), money


def _roll(rows: list, key: str, p5: bool) -> list[dict]:
    agg: dict = {}
    for r in rows:
        a = agg.setdefault(r[key], {key: r[key], "project": r["project"], "towers": 0, "units": 0, "sold": 0,
                                    "value_sold": 0, "billed": 0, "received": 0, "due": 0, "done": 0, "n_stages": 0,
                                    "area_sold": 0})  # fmt: skip
        a["towers"] += 1
        for k in ("units", "sold", "value_sold", "billed", "received", "due", "done", "n_stages"):
            a[k] += r[k]
        a["area_sold"] += r.get("_area", 0)
    for a in agg.values():
        a |= {"sold_pct": _pct(a["sold"], a["units"]), "collected_pct": _pct(a["received"], a["billed"]),
              "construction_pct": _pct(a["done"], a["n_stages"])}  # fmt: skip
    return list(agg.values())


# ---------- PRJ-1 Project Snapshot (merges project-statement) ----------
async def prj1(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    towers, rows, money = await _measures(user, f)
    ins = await instalments(user, f, towers)
    fin = await fin1.build(user, f)
    ft = fin["totals"]
    flats = await INV._flats(user, f)
    units, sold = len(flats), sum(1 for r in flats if r["status"] in SOLD)
    done = sum(t["done"] for t in towers.values())
    n_st = sum(t["n_stages"] for t in towers.values())
    today = clock.today()
    unb = [i for i in ins if i["state"] == "unbilled"]
    late = [(t, s) for t in towers.values() for s in t["stages"]
            if s.get("status") != "Completed" and s.get("planned_date") and s["planned_date"] < today.isoformat()]  # fmt: skip
    over90 = await _over90(user, f, today)
    holds = [h for h in (await INV.inv4(user, f))["holds"] if h.get("in_7d")]
    bk_raised = {}
    for i in ins:
        if i["state"] == "billed":
            bk_raised.setdefault(i["booking_id"], i)
    pend_agr = await _agreement_pending(user, f, towers)
    items = []
    for i in unb:
        items.append(_item(i, ["unbilled"], f"{i['booking']} · {i['stage']}", f"Not billed · {i['instalment']}",
                           f"/bookings/{i['booking_id']}", i["amount"]))  # fmt: skip
    for d in over90["rows"]:
        items.append(_item(d, ["over90"], f"{d['booking']} · {d['demand']}", f"Due {d['due_date']}",
                           f"/bookings/{d['booking_id']}", d["amount"]))  # fmt: skip
    for h in holds:
        items.append({"k_cube": ["holds"], "tower_id": h.get("tower_id"), "project_id": h.get("project_id"),
                      "_d": {"title": h["flat_code"], "sub": f"Hold expires {h.get('expires_on')}",
                             "link": h.get("_d", {}).get("link") or "/inventory/building", "figs": []}})  # fmt: skip
    for b in pend_agr:
        items.append(_item(b, ["agreement"], b["booking"], f"{b['raised_percent']} % billed · agreement not signed",
                           f"/bookings/{b['booking_id']}", None))  # fmt: skip
    for t, s in late:
        days = (today - date.fromisoformat(s["planned_date"])).days
        items.append({"k_cube": ["late"], "tower_id": t["tower_id"], "project_id": t["project_id"],
                      "_d": {"title": f"{t['tower']} · {s['name']}", "sub": f"{days} days late (planned {s['planned_date']})",
                             "link": f"/construction?block={t['tower_id']}", "figs": []}})  # fmt: skip
    facts = [
        {"id": "unbilled", "n": len(unb), "text": f"{len(unb)} completed-stage instalments not billed"
         + (f" ({inr(sum(i['amount'] for i in unb))})" if unb else " — all billed ✓")},
        {"id": "over90", "n": len(over90["rows"]), "text": f"{inr(over90['total'])} overdue more than 90 days"},
        {"id": "holds", "n": len(holds), "text": f"{len(holds)} holds expire this week"},
        {"id": "agreement", "n": len(pend_agr), "text": f"{len(pend_agr)} agreements pending beyond 10 %"},
        {"id": "late", "n": len(late), "text": f"{len(late)} stages past their planned date"},
    ]  # fmt: skip
    nxt = sorted((t["next"] | {"tower": t["tower"]} for t in towers.values() if t["next"]),
                 key=lambda s: (s.get("planned_date") or "9999", s["seq"]))  # fmt: skip
    totals = {"sold_pct": _pct(sold, units), "units": units, "sold": sold, "value_sold": ft["deal"],
              "collected_pct": _pct(ft["received"], ft["billed"]), "billed": ft["billed"], "received": ft["received"],
              "due": ft["due"], "construction_pct": _pct(done, n_st),
              "next_stage": f"{nxt[0]['tower']} · {nxt[0]['name']}" if nxt else "All stages done",
              "agreement_pending": len(pend_agr)}  # fmt: skip
    return _shell("PRJ-1", "Project Snapshot", "How is this project doing, in one look?", user, DEFS1 if p5 else DEFS1_AO,
                  totals=totals, facts=facts, towers=rows, trend=(fin.get("months") or [])[-6:],
                  donut=[{"status": "Sold", "n": sold}, {"status": "Unsold", "n": units - sold}],
                  items=items, insights=_ins1(totals, facts),
                  pairs=[("₹ sold = FIN-1", totals["value_sold"], ft["deal"]),
                         ("Due = FIN-1 balance due", totals["due"], sum(m.get("due", 0) for m in money.values())),
                         ("Σ tower ₹ sold = FIN-1", sum(r["value_sold"] for r in rows), ft["deal"]),
                         ("Sold units = INV-1 Booked + Sold", sold, sum(r["sold"] for r in rows))])  # fmt: skip


DEFS1 = [("₹ sold", "The total deal of live bookings (FIN-1)."),
         ("Collected %", "Received ÷ billed, from the ledger (FIN-1)."),
         ("Construction %", "Completed stages ÷ all stages, every stage weighted equally."),
         ("Agreement pending", "Live bookings billed beyond 10 % whose agreement is not signed.")]  # fmt: skip


DEFS1_AO = [("Agreement value", "The Agreement value of live bookings (FIN-1)."), *DEFS1[1:]]


def _item(r, cubes, title, sub, link, amount):
    return {"k_cube": cubes, "tower_id": r.get("tower_id"), "project_id": r.get("project_id"), "booking_id": r.get("booking_id"),
            "_d": {"title": title, "sub": sub, "link": link, "figs": [["Amount", amount, "", "m"]] if amount is not None else []}}  # fmt: skip


async def _over90(user: dict, f: dict, today: date) -> dict:
    p5 = B.sees_p5(user)
    lk = await B.lookups(user["company_id"])
    bks = {r["id"]: r for r in await B.bookings(user, f)}
    cut = (today - timedelta(days=90)).isoformat()
    rows = []
    async for d in db.demands.find({"booking_id": {"$in": list(bks)}, "voided": {"$ne": True}, "due_date": {"$lt": cut}},
                                   {"_id": 0}):  # fmt: skip
        paid = d.get("paid_paise", 0)
        left = (
            d["total_demand_paise"] - paid if p5 else d["account_demand_paise"] - max(paid - d["cash_demand_paise"], 0)
        )
        if left > 0:
            b = bks[d["booking_id"]]
            rows.append({"booking_id": b["id"], "booking": b["booking_number"], "demand": d["demand_number"],
                         "due_date": d["due_date"], "amount": left, "tower_id": b["block_id"], "project_id": b["project_id"],
                         "tower": lk["blocks"].get(b["block_id"], {}).get("name")})  # fmt: skip
    return {"rows": rows, "total": sum(r["amount"] for r in rows)}


async def _agreement_pending(user: dict, f: dict, towers: dict) -> list[dict]:
    ids = [r["id"] for r in await B.bookings(user, f) if r["block_id"] in towers]
    out = []
    async for b in db.bookings.find({"id": {"$in": ids}}, {"_id": 0, "money_snapshot": 0}):
        if not BR.is_agreed(b) and (b.get("raised_percent") or 0) > 10:
            out.append({"booking_id": b["id"], "booking": b["booking_number"], "raised_percent": b.get("raised_percent"),
                        "tower_id": b["block_id"], "project_id": b["project_id"]})  # fmt: skip
    return out


def _ins1(t, facts):
    out = [f"{t['sold_pct']} % of units sold; {t['collected_pct']} % of billed money collected."]
    out += [x["text"] for x in facts if x["n"]]
    return out


# ---------- PRJ-2 Construction vs Billing (merges construction-vs-plan, stage-bills) ----------
async def prj2(user: dict, f: dict) -> dict:
    towers = await _towers(user, f)
    ins = await instalments(user, f, towers)
    stage_dem = await _stage_demands(user, f, towers)
    by_t = defaultdict(lambda: {"billed": 0, "unbilled": 0, "pending": 0, "unbilled_n": 0})
    stages = defaultdict(lambda: {"billed": 0, "unbilled": 0, "bookings": set()})
    for i in ins:
        a = by_t[i["tower_id"]]
        a[i["state"]] += i["amount"]
        a["unbilled_n"] += i["state"] == "unbilled"
        st = stages[(i["tower_id"], i["stage_id"])]
        if i["state"] in ("billed", "unbilled"):
            st[i["state"]] += i["amount"]
            st["bookings"].add(i["booking_id"]) if i["state"] == "billed" else None
    trows = []
    for tid, t in towers.items():
        a = by_t[tid]
        whole = a["billed"] + a["unbilled"] + a["pending"]
        trows.append({k: t[k] for k in ("tower_id", "tower", "project_id", "project", "construction_pct", "done", "n_stages")}
                     | {"billed": a["billed"], "unbilled": a["unbilled"], "unbilled_n": a["unbilled_n"],
                        "billed_pct": _pct(a["billed"], whole)})  # fmt: skip
    srows = [{"tower": t["tower"], "tower_id": tid, "project_id": t["project_id"], "stage": f"{s['seq']}. {s['name']}",
              "status": s.get("status") or "Pending", "completed_on": s.get("completed_on"),
              "billed": stages[(tid, s["stage_id"])]["billed"], "unbilled": stages[(tid, s["stage_id"])]["unbilled"],
              "bookings_billed": len(stages[(tid, s["stage_id"])]["bookings"])}
             for tid, t in towers.items() for s in t["stages"] if s.get("status") == "Completed"]  # fmt: skip
    unb = [i for i in ins if i["state"] == "unbilled"]
    items = [_item(i, ["unbilled", "unbilled_amt"], f"{i['booking']} · {i['stage']}", f"{i['instalment']} · not billed",
                   f"/bookings/{i['booking_id']}", i["amount"]) for i in unb]  # fmt: skip
    items += [_item(r, ["done"], f"{r['tower']} · {r['stage']}", f"Completed {r['completed_on'] or '—'}",
                    f"/construction?block={r['tower_id']}", r["billed"]) for r in srows]  # fmt: skip
    billed = sum(r["billed"] for r in trows)
    totals = {"stages_done": sum(t["done"] for t in towers.values()), "stages": sum(t["n_stages"] for t in towers.values()),
              "billed": billed, "unbilled_n": len(unb), "unbilled": sum(i["amount"] for i in unb)}  # fmt: skip
    return _shell("PRJ-2", "Construction vs Billing", "Have we billed every completed stage?", user, DEFS2,
                  totals=totals, towers=trows, stages=srows, unbilled=unb, items=items, insights=_ins2(totals),
                  pairs=[("Σ billed stage instalments (engine) = Σ live stage bills (Construction vs plan rule)",
                          billed, stage_dem)])  # fmt: skip


DEFS2 = [("Billed", "Stage instalments the dues engine shows as raised, absorbed, or billed with the next stage."),
         ("Unbilled completed", "A Completed stage while a live booking's instalment on it has no live bill, by the "
          "dues engine's own instalment state. It should be 0."),
         ("Billed %", "Billed ÷ all stage instalments of the tower's live bookings.")]  # fmt: skip


async def _stage_demands(user, f, towers) -> int:
    """The classic Construction-vs-plan rule (live, non-voided ON_STAGE/ON_POSSESSION bills), for live bookings."""
    p5 = B.sees_p5(user)
    ids = [r["id"] for r in await B.bookings(user, f) if r["block_id"] in towers]
    tot = 0
    async for d in db.demands.find({"booking_id": {"$in": ids}, "voided": {"$ne": True},
                                    "trigger_type": {"$in": list(STAGE_TRIGGERS)}},
                                   {"_id": 0, "total_demand_paise": 1, "account_demand_paise": 1}):  # fmt: skip
        tot += d["total_demand_paise"] if p5 else d["account_demand_paise"]
    return tot


def _ins2(t):
    if t["unbilled_n"]:
        return [
            f"{t['unbilled_n']} completed-stage instalments are not billed ({inr(t['unbilled'])}). Raise them from the tower's construction page."
        ]
    return ["Every completed stage is billed ✓"]


# ---------- PRJ-3 Next Demands Forecast (merges plan-position) ----------
async def prj3(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    towers = await _towers(user, f)
    ins = [i for i in await instalments(user, f, towers) if i["state"] == "pending"]
    timeline, months, table = [], defaultdict(int), []
    for tid, t in towers.items():
        st = []
        for s in t["stages"]:
            if s.get("status") == "Completed":
                continue
            mine = [i for i in ins if i["tower_id"] == tid and i["stage_id"] == s["stage_id"]]
            amt = sum(i["amount"] for i in mine)
            st.append({"stage": s["name"], "seq": s["seq"], "planned": s.get("planned_date"), "amount": amt,
                       "account": sum(i["account"] for i in mine), **({"p5": sum(i["p5"] for i in mine)} if p5 else {}),
                       "bookings": len({i["booking_id"] for i in mine}),
                       "agreement_pending": len({i["booking_id"] for i in mine if not i["agreed"]})})  # fmt: skip
            months[(s.get("planned_date") or "")[:7] or NOSCHED] += amt
        timeline.append({"tower_id": tid, "tower": t["tower"], "project": t["project"], "stages": st})
        if st:
            n = st[0]
            table.append({"tower_id": tid, "project_id": t["project_id"], "tower": t["tower"], "project": t["project"],
                          "next_stage": n["stage"], "planned": n["planned"] or NOSCHED, "bookings": n["bookings"],
                          "amount": n["amount"], "account": n["account"], **({"p5": n["p5"]} if p5 else {}),
                          "agreement_pending": n["agreement_pending"]})  # fmt: skip
    nxt_ids = {(r["tower_id"], r["next_stage"]) for r in table}
    items = [_item(i, ["next"] if (i["tower_id"], i["stage"]) in nxt_ids else ["later"], f"{i['booking']} · {i['stage']}",
                   i["instalment"], f"/bookings/{i['booking_id']}", i["amount"]) for i in ins]  # fmt: skip
    mrows = sorted(
        ({"month": k, "amount": v} for k, v in months.items()), key=lambda m: (m["month"] == NOSCHED, m["month"])
    )
    totals = {"towers_pending": len(table), "next_amount": sum(r["amount"] for r in table),
              "next_account": sum(r["account"] for r in table), **({"next_p5": sum(r["p5"] for r in table)} if p5 else {}),
              "agreement_pending": sum(r["agreement_pending"] for r in table), "pending": sum(i["amount"] for i in ins),
              "unscheduled": months.get(NOSCHED, 0)}  # fmt: skip
    return _shell("PRJ-3", "Next Demands Forecast", "When the next stage completes, how much gets billed?", user, DEFS3 if p5 else DEFS3_AO,
                  totals=totals, table=table, timeline=timeline, months=mrows, items=items,
                  insights=[f"Next stages will bill {inr(totals['next_amount'])} across {len(table)} towers."],
                  pairs=[("Σ months = Σ pending stage instalments", sum(m["amount"] for m in mrows), totals["pending"]),
                         ("Σ timeline = Σ pending stage instalments",
                          sum(s["amount"] for t in timeline for s in t["stages"]), totals["pending"])])  # fmt: skip


DEFS3 = [("₹ to bill", "The dues engine's own preview of each not-yet-billed stage instalment under the booking's billing "
          "rule (P5 first, Account overflow, the 10 % cap). Account-only viewers see the Account share."),
         (NOSCHED, "Stages with no planned date. No date is guessed.")]  # fmt: skip


# ---------- PRJ-4 Tower & Project Comparison (new) ----------
async def prj4(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    towers, rows, money = await _measures(user, f)
    flats = await INV._flats(user, f)
    for r in rows:
        r["_area"] = sum(x.get("area") or 0 for x in flats if x["tower_id"] == r["tower_id"] and x["status"] in SOLD)
    projects = _roll(rows, "project_id", p5)
    keys = ["sold_pct", "value_sold", "collected_pct", "due", "construction_pct", *(["avg_rate"] if p5 else [])]
    if p5:
        for p in projects:
            p["avg_rate"] = round(p["value_sold"] / p["area_sold"]) if p["area_sold"] else 0
    for r in rows:
        r.pop("_area", None)
    avg = {k: (sum(r[k] for r in rows) / len(rows) if rows else 0) for k in keys}
    for r in rows:
        r["chips"] = {k: ("ahead" if (r[k] < avg[k] if k == "due" else r[k] > avg[k]) else "behind") for k in keys}
        r["score"] = sum(1 for v in r["chips"].values() if v == "ahead")
    for p in projects:
        p.pop("area_sold", None)
    rank = sorted(rows, key=lambda r: (-r["score"], -r["sold_pct"]))
    items = [{"k_cube": ["tower"], "tower_id": r["tower_id"], "project_id": r["project_id"],
              "_d": {"title": r["tower"], "sub": f"{r['sold_pct']} % sold · {r['construction_pct']} % built",
                     "link": f"/construction?block={r['tower_id']}", "figs": [["₹ sold", r["value_sold"], "", "m"]]}}
             for r in rows]  # fmt: skip
    fin = (await fin1.build(user, f))["totals"]
    totals = {"towers": len(rows), "projects": len(projects), "value_sold": sum(r["value_sold"] for r in rows),
              "due": sum(r["due"] for r in rows)}  # fmt: skip
    return _shell("PRJ-4", "Tower & Project Comparison", "Which tower or project is ahead, and which is behind?", user,
                  DEFS4 if p5 else DEFS4[1:], totals=totals, measures=keys, towers=rows, projects=projects, ranking=rank,
                  items=items, insights=[f"{rank[0]['tower']} leads on {rank[0]['score']} of {len(keys)} measures."] if rank else [],
                  pairs=[("Σ tower ₹ sold = FIN-1", totals["value_sold"], fin["deal"]),
                         ("Σ tower due = FIN-1 balance due", totals["due"], fin["due"])])  # fmt: skip


DEFS4 = [("Average rate", "₹ sold ÷ sq ft of booked and sold flats."),
         ("Ahead / behind", "Against the average of the towers shown; for Due, lower is ahead.")]  # fmt: skip


# ---------- PRJ-5 Milestones & Delays (new) ----------
async def prj5(user: dict, f: dict) -> dict:
    towers = await _towers(user, f)
    ins = [i for i in await instalments(user, f, towers) if i["state"] == "pending"]
    hist = defaultdict(list)
    async for a in db.audit_logs.find({"company_id": user["company_id"], "action": "construction.planned_date",
                                       "entity_id": {"$in": list(towers)}},
                                      {"_id": 0, "entity_id": 1, "before": 1, "after": 1, "created_at": 1}).sort("created_at", 1):  # fmt: skip
        hist[(a["entity_id"], (a.get("after") or {}).get("stage_id"))].append(a)
    today = clock.today()
    rows = []
    for tid, t in towers.items():
        for s in t["stages"]:
            h = hist.get((tid, s["stage_id"]), [])
            first = h[0] if h else None
            baseline = (
                ((first.get("before") or {}).get("planned_date") or (first.get("after") or {}).get("planned_date"))
                if first
                else None
            )
            baseline = baseline or s.get("planned_date")
            replans = sum(1 for a in h if (a.get("before") or {}).get("planned_date"))
            done = s.get("status") == "Completed"
            delay, state = None, "Not yet scheduled"
            if baseline:
                if done and s.get("completed_on"):
                    delay = (date.fromisoformat(s["completed_on"][:10]) - date.fromisoformat(baseline)).days
                    state = "Delayed" if delay > 0 else "On time"
                elif not done:
                    delay = (today - date.fromisoformat(baseline)).days
                    state = "Running late" if delay > 0 else "Scheduled"
            elif done:
                state = "Done (no plan)"
            amt = (
                sum(i["amount"] for i in ins if i["tower_id"] == tid and i["stage_id"] == s["stage_id"])
                if state == "Running late"
                else 0
            )
            rows.append({"tower_id": tid, "project_id": t["project_id"], "tower": t["tower"], "project": t["project"],
                         "stage": f"{s['seq']}. {s['name']}", "status": s.get("status") or "Pending",
                         "baseline": baseline, "planned": s.get("planned_date"), "actual": s.get("completed_on"),
                         "delay_days": delay if delay is None or delay > 0 else 0, "state": state, "replans": replans,
                         "replanned": f"Re-planned {replans} time{'s' if replans != 1 else ''}" if replans else "",
                         "waiting": amt})  # fmt: skip
    key = {"On time": "ontime", "Delayed": "delayed", "Running late": "late", "Not yet scheduled": "nosched"}
    items = [{"k_cube": [key.get(r["state"], "other"), *(["replanned"] if r["replans"] else [])], "tower_id": r["tower_id"],
              "project_id": r["project_id"],
              "_d": {"title": f"{r['tower']} · {r['stage']}", "sub": f"{r['state']}" + (f" · {r['delay_days']} days" if r["delay_days"] else "") + (f" · {r['replanned']}" if r["replanned"] else ""),
                     "link": f"/construction?block={r['tower_id']}", "figs": [["₹ waiting", r["waiting"], "", "m"]] if r["waiting"] else []}}
             for r in rows]  # fmt: skip
    dl = [r["delay_days"] for r in rows if r["state"] in ("Delayed", "Running late")]
    totals = {"on_time": sum(r["state"] == "On time" for r in rows), "delayed": sum(r["state"] == "Delayed" for r in rows),
              "running_late": sum(r["state"] == "Running late" for r in rows),
              "avg_delay": round(sum(dl) / len(dl)) if dl else 0, "waiting": sum(r["waiting"] for r in rows),
              "not_scheduled": sum(r["state"] == "Not yet scheduled" for r in rows),
              "replanned": sum(1 for r in rows if r["replans"])}  # fmt: skip
    waiting_engine = sum(i["amount"] for i in ins for r in rows
                         if r["state"] == "Running late" and r["tower_id"] == i["tower_id"] and r["stage"].split(". ", 1)[1] == i["stage"])  # fmt: skip
    return _shell("PRJ-5", "Milestones & Delays", "Are stages on time, and what does delay cost in collections?", user,
                  DEFS5, totals=totals, rows=rows, delayed=[r for r in rows if r["delay_days"]],
                  replanned=[r for r in rows if r["replans"]], items=items,
                  insights=[f"{totals['running_late']} stages running late, {inr(totals['waiting'])} waiting to be billed."],
                  pairs=[("₹ waiting = engine preview of running-late stages", totals["waiting"], waiting_engine)])  # fmt: skip


DEFS5 = [("Baseline", "The first planned date in the audit log (construction.planned_date), else the current one."),
         ("Delay", "Completed: completed on − baseline. Pending past its baseline: today − baseline (running late)."),
         ("Not yet scheduled", "No planned date. No date is invented."),
         ("₹ waiting", "The dues engine's preview of the running-late stages' not-yet-billed instalments.")]  # fmt: skip

DEFS3_AO = [
    ("₹ to bill", "The dues engine's own preview of each not-yet-billed stage instalment, Account share."),
    DEFS3[1],
]

BUILDERS = {"PRJ-1": prj1, "PRJ-2": prj2, "PRJ-3": prj3, "PRJ-4": prj4, "PRJ-5": prj5}
