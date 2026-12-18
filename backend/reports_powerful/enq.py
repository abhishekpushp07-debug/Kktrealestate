"""A5 ENQ-1…5 Powerful Inquiries. Read-only: every figure is summed from the rows of the classic lead report it merges
(reports_v3.leads providers on the same data stamp; follow-up state from services.follow_up), so each ties to it."""

from collections import defaultdict
from datetime import date, timedelta

from db import db
from reports_powerful import inv as INV
from reports_v3 import leads as LD
from services import clock, follow_up
from services.pdf import inr

STEPS = LD.STAGES[:6]  # New → … → Converted ("Booked"); Lost sits aside
STEP_LABEL = {"Site Visit Scheduled": "Visit scheduled", "Site Visit Done": "Visit done", "Converted": "Booked"}
LIVE = {"ENQ-3", "ENQ-5"}  # follow-up state moves with the clock, so these are never served from a cached build


def _p(f: dict, period: bool = True) -> dict:
    p = {"project": f.get("projects") or None, "source": f.get("sources") or None, "owner": f.get("sales") or None}
    if period:
        p |= {"period_from": f.get("from_date"), "period_to": f.get("to_date")}
    return p


async def _ctx(user: dict, f: dict, key: str = "lead-register", period: bool = True) -> dict:
    return (await INV._ctx(user, key)) | {"params": _p(f, period)}


async def _leads(user: dict, ctx: dict) -> list[dict]:
    return await LD.base(user, ctx["stamp"])


SLIM = ("lead_id", "lead_number", "name", "phone", "project", "source", "owner", "status", "created_on", "age_days",
        "next_follow_up", "follow_up_state", "follow_up_days_late", "last_note", "lost_reason", "lost_on")  # fmt: skip


def _slim(rows: list) -> list[dict]:
    """The table rows the screen and exports show (the full lead row stays behind the drill / Data sheet)."""
    return [{k: r.get(k) for k in SLIM} for r in rows]


def _pct(a, b) -> float:
    return round(100 * a / b, 1) if b else 0


def _lead_item(r: dict, cubes: list, sub: str | None = None) -> dict:
    return r | {"k_cube": cubes, "_d": {"title": f"{r['lead_number']} · {r['name']}", "sub": sub or f"{r['status']} · {r['owner']}",
                                        "link": f"/leads/{r['lead_id']}", "figs": []}}  # fmt: skip


def _shell(code, name, q, user, defs, **kw):
    return INV._shell(code, name, q, user, defs, **kw)


def _reach(rows: list) -> dict:
    order = {s: i for i, s in enumerate(STEPS)}
    reach = dict.fromkeys(STEPS, 0)
    for r in rows:
        i = order.get(r["status"])
        for s in STEPS[: (i + 1) if i is not None else 0]:
            reach[s] += 1
    return reach


def _window(f: dict) -> tuple[str, str, str, str]:
    """This period (the filter, else this month to date) and the one before it, of the same length."""
    t = clock.today()
    a = date.fromisoformat(f["from_date"]) if f.get("from_date") else t.replace(day=1)
    b = date.fromisoformat(f["to_date"]) if f.get("to_date") else t
    n = (b - a).days + 1
    return a.isoformat(), b.isoformat(), (a - timedelta(days=n)).isoformat(), (a - timedelta(days=1)).isoformat()


# ---------- ENQ-1 Inquiry Funnel (merges lead-funnel) ----------
async def enq1(user: dict, f: dict) -> dict:
    ctx = await _ctx(user, f, "lead-funnel")
    base = await _leads(user, ctx)
    rows = LD._filtered(base, ctx["params"])
    classic = await LD.funnel(user, ctx)
    n, reach = len(rows), _reach(rows)
    lost = sum(r["status"] == "Lost" for r in rows)
    steps, prev = [], None
    for s in STEPS:
        steps.append({"stage": s, "label": STEP_LABEL.get(s, s), "reached": reach[s], "now": sum(r["status"] == s for r in rows),
                      "pct": _pct(reach[s], n), "step_pct": _pct(reach[s], prev) if prev is not None else 100.0})  # fmt: skip
        prev = reach[s]
    totals = {"inquiries": n, "contacted_pct": _pct(reach["Contacted"], n), "visit_pct": _pct(reach["Site Visit Done"], n),
              "booked_pct": _pct(reach["Converted"], n), "lost_pct": _pct(lost, n), "booked": reach["Converted"], "lost": lost}  # fmt: skip
    m0 = clock.today().replace(day=1).isoformat()
    totals["this_month"] = len(LD._filtered(base, _p(f, False) | {"period_from": m0, "period_to": clock.today_iso()}))
    by_p: dict = defaultdict(list)
    for r in rows:
        by_p[(r["project_id"], r["project"])].append(r)
    projects = [{"project_id": k[0], "project": k[1], "inquiries": len(v), "lost": sum(x["status"] == "Lost" for x in v),
                 **{STEP_LABEL.get(s, s): c for s, c in _reach(v).items()}} for k, v in sorted(by_p.items(), key=lambda x: -len(x[1]))]  # fmt: skip
    a, b, pa, pb = _window(f)
    nf = _p(f, False)
    cur, old = (LD._filtered(base, nf | {"period_from": x, "period_to": y}) for x, y in ((a, b), (pa, pb)))
    compare = [{"period": lab, "from": x, "to": y, "inquiries": len(rs), "booked": _reach(rs)["Converted"],
                "lost": sum(r["status"] == "Lost" for r in rs), "booked_pct": _pct(_reach(rs)["Converted"], len(rs))}
               for lab, x, y, rs in (("This period", a, b, cur), ("Previous period", pa, pb, old))]  # fmt: skip
    order = {s: i for i, s in enumerate(STEPS)}
    items = [_lead_item(r, ["inquiries", *STEPS[: order[r["status"]] + 1]] if r["status"] in order else ["inquiries", "Lost"])
             for r in rows]  # fmt: skip
    by_c = {r["stage"]: r for r in classic}
    pairs = [("Inquiries = classic lead-funnel leads", n, sum(r["leads"] for r in classic)),
             *((f"{STEP_LABEL.get(s, s)} reached = classic lead-funnel", reach[s], by_c[s]["reached"]) for s in STEPS),
             ("Lost = classic lead-funnel Lost", lost, by_c["Lost"]["leads"])]  # fmt: skip
    defs = [("Inquiries", "Leads whose enquiry date is in the period (all leads when no period is set)."),
            ("Reached", "A lead counts at its current stage and every stage before it (the classic lead-funnel rule)."),
            ("Contacted % · Visit % · Booked %", "Leads that reached Contacted, Visit done or Booked (Converted) ÷ inquiries."),
            ("Lost %", "Leads now Lost ÷ inquiries."),
            ("Period compare", "This period (or this month to date) against the period of the same length just before it.")]  # fmt: skip
    ins = [f"{n} inquiries; {totals['booked']} booked ({totals['booked_pct']} %), {lost} lost ({totals['lost_pct']} %).",
           f"{compare[0]['inquiries']} inquiries this period against {compare[1]['inquiries']} the period before."]  # fmt: skip
    return _shell("ENQ-1", "Inquiry Funnel", "How many inquiries turn into bookings?", user, defs, pairs=pairs,
                  totals=totals, steps=steps, projects=projects, compare=compare, items=items, insights=ins)  # fmt: skip


# ---------- ENQ-2 Source Performance (merges source-performance) ----------
async def enq2(user: dict, f: dict) -> dict:
    ctx = await _ctx(user, f, "source-performance")
    rows = LD._filtered(await _leads(user, ctx), ctx["params"])
    src = sorted(await LD.sources(user, ctx), key=lambda s: (-s["converted"], -s["booking_value"], str(s["source"])))
    best = src[0]["source"] if src and src[0]["converted"] else None
    totals = {"best": best or "—", "best_bookings": src[0]["converted"] if src else 0, "leads": sum(s["leads"] for s in src),
              "bookings": sum(s["converted"] for s in src), "booked_value": sum(s["booking_value"] for s in src),
              "visited": sum(s["visited"] for s in src), "sources": len(src)}  # fmt: skip
    for s in src:
        s["k"] = s["source"]
    items = [_lead_item(r, [r["source"], *(["booked"] if r["status"] == "Converted" else [])],
                        f"{r['source']} · {r['status']}") | {"k_source": r["source"]} for r in rows]  # fmt: skip
    pairs = [("Leads = Σ classic source-performance leads", len(rows), totals["leads"]),
             ("Bookings = Σ classic converted", sum(r["status"] == "Converted" for r in rows), totals["bookings"]),
             ("₹ booked = Σ classic booking value", sum(r["booking_value"] for r in rows), totals["booked_value"])]  # fmt: skip
    defs = [("Best source", "The source with the most bookings (ties: more ₹ booked)."),
            ("Bookings", "Leads now Converted, per source (the classic source-performance rule)."),
            ("₹ booked", "The agreement value of the bookings made from those leads, as in the classic report."),
            ("Visited", "Leads with at least one Completed site visit.")]  # fmt: skip
    ins = [f"{best} brings the most bookings ({totals['best_bookings']})." if best else "No source has a booking yet.",
           f"{totals['bookings']} bookings from {totals['leads']} leads across {len(src)} sources."]  # fmt: skip
    return _shell("ENQ-2", "Source Performance", "Which sources bring real buyers?", user, defs, pairs=pairs,
                  totals=totals, sources=src, items=items, insights=ins)  # fmt: skip


# ---------- ENQ-3 Follow-up Discipline & Response Time (merges follow-ups, response-time) ----------
async def _logs(ids: list) -> dict:
    return {
        x["id"]: x.get("follow_ups") or []
        async for x in db.leads.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "follow_ups": 1})
    }


def _discipline(rows: list, logs: dict, f: dict) -> list[dict]:
    """REQ-874: a logged follow-up is on time when its `at` is no later than the promise of the entry before it."""
    a, b = f.get("from_date"), f.get("to_date")
    out = []
    for r in rows:
        fus = logs.get(r["lead_id"], [])
        for prev, cur in zip(fus, fus[1:], strict=False):
            if not prev.get("next_follow_up_at") or not cur.get("at"):
                continue
            day = clock.day_of(cur["at"])
            if (a and day < a) or (b and day > b):
                continue
            due = follow_up.due_at(prev["next_follow_up_at"])
            on = follow_up.due_at(cur["at"]) <= due  # a full timestamp parses as itself (UTC)
            out.append({"lead_id": r["lead_id"], "lead_number": r["lead_number"], "name": r["name"], "owner": r["owner"],
                        "owner_id": r["owner_id"], "promised": clock.day_of(prev["next_follow_up_at"]), "logged": day,
                        "on_time": on, "result": "On time" if on else "Late"})  # fmt: skip
    return out


async def enq3(user: dict, f: dict) -> dict:
    ctx = await _ctx(user, f, "response-time")
    base = await _leads(user, ctx)
    rows = LD._filtered(base, ctx["params"])
    resp = LD.resp_totals({}, rows)
    fu_rows = LD._filtered(await LD.follow_ups(user, ctx), _p(f, False))  # state is "now", whatever the enquiry date
    fu = LD.fu_totals({}, fu_rows)["fu"]
    disc = _discipline(LD._filtered(base, _p(f, False)), await _logs([r["lead_id"] for r in fu_rows + rows]), f)
    on = sum(d["on_time"] for d in disc)
    per: dict = defaultdict(lambda: {"on_time": 0, "late": 0})
    for d in disc:
        per[d["owner"]]["on_time" if d["on_time"] else "late"] += 1
    people = [
        {"owner": k, **v, "on_time_pct": _pct(v["on_time"], v["on_time"] + v["late"])} for k, v in sorted(per.items())
    ]
    due = sorted([r for r in fu_rows if r["follow_up_state"] in ("Overdue", "Today")],
                 key=lambda r: (-r["follow_up_days_late"], r["next_follow_up"] or ""))  # fmt: skip
    totals = {"median_h": resp["median_h"], "responded": resp["responded"], "inquiries": resp["n"], "due_today": fu["Today"],
              "overdue": fu["Overdue"], "upcoming": fu["Upcoming"], "missed": fu["Overdue"], "logged": len(disc),
              "on_time": on, "late": len(disc) - on, "on_time_pct": _pct(on, len(disc))}  # fmt: skip
    bands = [{"band": k, "n": v} for k, v in resp["bands"].items()]
    items = [_lead_item(r, [r["follow_up_state"].lower(), *(["missed"] if r["follow_up_state"] == "Overdue" else [])],
                        f"{r['follow_up_state']} · due {r['next_follow_up']} · {r['owner']}") for r in fu_rows]  # fmt: skip
    items += [_lead_item(r, [r["response_band"]], f"First reply: {r['response_band']}") for r in rows]
    pairs = [("Due today = classic follow-ups Today", len([r for r in fu_rows if r["follow_up_state"] == "Today"]), fu["Today"]),
             ("Overdue = classic follow-ups Overdue", len(due) - fu["Today"], fu["Overdue"]),
             ("Response bands = classic response-time leads", sum(b["n"] for b in bands), len(rows)),
             ("On time + late = follow-ups judged", totals["on_time"] + totals["late"], len(disc))]  # fmt: skip
    defs = [("First reply", "The first stage change after New, minus the enquiry time (the classic response-time rule)."),
            ("Due today · Overdue", "Open leads whose next follow-up is later today or already past (services/follow_up); "
                                    "a date-only follow-up is due at the end of that business day."),
            ("Missed", "Open leads whose current follow-up is Overdue (the classic state)."),
            ("On time", "A logged follow-up whose time is no later than the date promised in the entry before it, a "
                        "date-only promise counting to the end of that business day. Otherwise it is late."),
            ("Period", "The period filters the enquiry date for response times and the logged date for on-time; "
                       "due and overdue are always as of now.")]  # fmt: skip
    ins = [f"Median first reply {resp['median_h']} h." if resp["median_h"] is not None else "No first replies yet.",
           f"{fu['Overdue']} follow-ups overdue, {fu['Today']} due today.",
           f"{on} of {len(disc)} logged follow-ups were on time ({totals['on_time_pct']} %)."]  # fmt: skip
    return _shell("ENQ-3", "Follow-up Discipline & Response Time", "Do we reply fast and follow up on time?", user, defs,
                  pairs=pairs, totals=totals, bands=bands, people=people, due=_slim(due), discipline=disc, items=items,
                  insights=ins)  # fmt: skip


# ---------- ENQ-4 Site Visits & Conversion (merges visit-register, visit-conversion) ----------
async def enq4(user: dict, f: dict) -> dict:
    ctx = await _ctx(user, f, "visit-register", False)
    leads = {r["lead_number"]: r for r in await _leads(user, ctx)}
    vs = await LD.visits(user, ctx)
    a, b = f.get("from_date"), f.get("to_date")
    vs = [v for v in vs if (not f.get("projects") or v["project_id"] in f["projects"])
          and (not f.get("sales") or v["owner_id"] in f["sales"]) and (not f.get("sources") or v["source"] in f["sources"])
          and (not a or (v["date"] or "") >= a) and (not b or (v["date"] or "") <= b)]  # fmt: skip
    vt = LD.visit_totals({}, vs)
    per_lead: dict = defaultdict(int)
    for v in vs:
        per_lead[v["lead_number"]] += 1
    weeks: dict = defaultdict(lambda: {"visits": 0, "completed": 0, "converted": 0})
    groups: dict = defaultdict(lambda: {"visits": 0, "completed": 0, "no_show": 0, "converted": 0})
    for v in vs:
        d = date.fromisoformat(v["date"])
        w = weeks[(d - timedelta(days=d.weekday())).isoformat()]
        w["visits"] += 1
        w["completed"] += v["status"] == "Completed"
        w["converted"] += v["converted"] == "Yes"
        g = groups[(v["project"], v["owner"])]
        g["visits"] += 1
        g["completed"] += v["status"] == "Completed"
        g["no_show"] += v["status"] == "No-show"
        g["converted"] += v["converted"] == "Yes"
    weekly = [
        {"week": k, **w, "conversion_pct": _pct(w["converted"], w["completed"])} for k, w in sorted(weeks.items())
    ]
    by = [{"project": k[0], "owner": k[1], **g, "conversion_pct": _pct(g["converted"], g["completed"])}
          for k, g in sorted(groups.items(), key=lambda x: -x[1]["visits"])]  # fmt: skip
    c = vt["by_status"]
    totals = {"visits": vt["n"], "completed": c.get("Completed", 0), "no_show": c.get("No-show", 0),
              "cancelled": c.get("Cancelled", 0), "converted": vt["converted_n"], "conversion_pct": vt["conversion_pct"],
              "repeat": sum(1 for k, n in per_lead.items() if n > 1 and k != "—")}  # fmt: skip
    items = []
    for v in vs:
        ld = leads.get(v["lead_number"]) or {}
        cubes = ["visits", v["status"].lower(), *(["converted"] if v["converted"] == "Yes" else []),
                 *(["repeat"] if per_lead[v["lead_number"]] > 1 and v["lead_number"] != "—" else [])]  # fmt: skip
        items.append(v | {"lead_id": ld.get("lead_id"), "k_cube": cubes,
                          "_d": {"title": f"{v['visit_number']} · {v['name']}", "sub": f"{v['date']} · {v['status']} · {v['owner']}",
                                 "link": f"/leads/{ld['lead_id']}" if ld else "/leads?tab=visits", "figs": []}})  # fmt: skip
    pairs = [("Visits = classic visit-register rows", len(vs), vt["n"]),
             ("Completed + No-show + others = visits", sum(c.values()), vt["n"]),
             ("Booked = classic visit-conversion booked (completed visits whose lead converted)",
              sum(1 for v in vs if v["status"] == "Completed" and v["converted"] == "Yes"), vt["converted_n"])]  # fmt: skip
    defs = [("Visit → booking %", "Completed visits whose lead converted ÷ completed visits (the classic visit-conversion rule)."),
            ("Repeat visits", "Leads with more than one visit in the selection."),
            ("No-show", "Visits marked No-show."),
            ("Period", "The visit date.")]  # fmt: skip
    ins = [f"{totals['visits']} visits, {totals['completed']} completed, {totals['no_show']} no-show.",
           f"{totals['conversion_pct']} % of completed visits turned into bookings; {totals['repeat']} leads came back."]  # fmt: skip
    return _shell("ENQ-4", "Site Visits & Conversion", "Do visits turn into bookings?", user, defs, pairs=pairs,
                  totals=totals, weekly=weekly, groups=by, visits=sorted(items, key=lambda v: v["date"] or "", reverse=True),
                  items=items, insights=ins)  # fmt: skip


# ---------- ENQ-5 Team Pipeline, Lead Ageing & Lost Reasons (merges team-pipeline, lead-ageing, lost-leads, lead-register) ----------
async def enq5(user: dict, f: dict) -> dict:
    ctx = await _ctx(user, f, "team-pipeline", False)
    base = await _leads(user, ctx)
    rows = LD._filtered(base, _p(f))  # register: enquiry date
    team = await LD.team(user, ctx)
    aged = LD._filtered([r for r in base if r["open"]], _p(f, False))
    age = LD.age_totals({}, aged)
    lost = LD._filtered([r for r in base if r["status"] == "Lost"], _p(f, False) | {"period_from": f.get("from_date"),
                        "period_to": f.get("to_date")}, "lost_on")  # fmt: skip
    lt = LD.lost_totals({}, lost)
    totals = {"open": len(aged), "pipeline_value": sum(r["budget"] for r in aged), "booked": sum(t["converted"] for t in team),
              "lost": len(lost), "avg_age": round(sum(r["age_days"] for r in aged) / len(aged), 1) if aged else 0,
              "idle_30": age["idle_30"], "register": len(rows)}  # fmt: skip
    stack = [{"owner": t["owner"], "owner_id": t["owner_id"], **{k: t[k] for k in ("new", "contacted", "visit_scheduled", "visit_done",
              "negotiation", "converted", "lost", "fu_overdue", "visits_next_7", "open")}} for t in sorted(team, key=lambda t: -t["open"])]  # fmt: skip
    reasons = sorted(({"reason": k, "n": v} for k, v in lt["reasons"].items()), key=lambda x: -x["n"])
    bands = [{"band": k, "n": v} for k, v in age["bands"].items()]
    items = [_lead_item(r, [*(["open", r["age_band"]] if r["open"] else []), *(["idle"] if r["open"] and r["idle_days"] > 30 else [])])
             for r in aged]  # fmt: skip
    items += [_lead_item(r, ["lost", r["lost_reason"]], f"Lost · {r['lost_reason']}") for r in lost]
    pairs = [("Open = Σ classic team-pipeline open", len(aged), sum(t["open"] for t in team)),
             ("Open = classic lead-ageing leads", len(aged), age["n"]),
             ("Lost = classic lost-leads", sum(r["n"] for r in reasons), lt["n"]),
             ("Register = classic lead-register (enquiry date)", len(rows), len(LD._filtered(base, _p(f))))]  # fmt: skip
    defs = [("Pipeline value (stated budgets)", "The sum of the stated maximum budget of the open leads. It is what buyers "
                                                "said they could spend, not a booking value."),
            ("Open", "Leads in New, Contacted, Visit scheduled, Visit done or Negotiation."),
            ("Average age", "Days since enquiry, averaged over the open leads."),
            ("Ageing bands", "0–7, 8–30, 31–90 and over 90 days since enquiry; idle = no action for over 30 days."),
            ("Lost", "Leads now Lost; the period filters the day they were lost.")]  # fmt: skip
    ins = [f"{len(aged)} open leads; pipeline value (stated budgets) {inr(totals['pipeline_value'])}.",
           f"{age['idle_30']} open leads untouched for over 30 days.",
           f"Top lost reason: {reasons[0]['reason']} ({reasons[0]['n']})." if reasons else "No lost leads."]  # fmt: skip
    return _shell("ENQ-5", "Team Pipeline, Lead Ageing & Lost Reasons", "What is each person's pipeline, and why do we lose?",
                  user, defs, pairs=pairs, totals=totals, team=stack, bands=bands, reasons=reasons, lost_rows=_slim(lost),
                  register=_slim(rows), items=items, insights=ins)  # fmt: skip


BUILDERS = {"ENQ-1": enq1, "ENQ-2": enq2, "ENQ-3": enq3, "ENQ-4": enq4, "ENQ-5": enq5}
