"""A5 Q-157: ENQ-1…5 against the 10 classic lead reports over project × source × owner × period. Usage:
python tools/lab/a5_tieout.py BASE_URL  (admin login; read-only)."""

import itertools
import os
import sys
import time
from datetime import date, timedelta

import requests

BASE = sys.argv[1].rstrip("/")
API = f"{BASE}/api"
tok = requests.post(
    f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}, timeout=30
).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
TODAY = date.today()


def _go(method, url, **kw):
    while True:  # wait out the rate limit rather than fail
        r = requests.request(method, url, headers=H, timeout=120, **kw)
        if r.status_code != 429:
            return r
        time.sleep(r.json().get("retry_after", 5))


def enq(code, f):
    r = _go("POST", f"{API}/powerful/enq/{code}", json={"filters": f})
    assert r.status_code == 200, (code, r.status_code, r.text[:200])
    return r.json()


def v3(key, q):
    q = {k: v for k, v in q.items() if v} | {"page_size": 500}
    r = _go("GET", f"{API}/reports/v3/{key}", params=q)
    assert r.status_code == 200, (key, q, r.status_code, r.text[:200])
    return r.json()


def rows_all(key, q):
    out, page = [], 1
    while True:
        d = v3(key, q | {"page": page})
        out += d["rows"]
        if len(out) >= d["count"] or not d["rows"]:
            return d, out
        page += 1


opts = requests.get(f"{API}/powerful/lead-options", headers=H, timeout=30).json()
meta = requests.get(f"{API}/powerful/meta", headers=H, timeout=30).json()
projects = [None] + [p["id"] for p in meta["projects"]][:2]
sources = [None] + [s["id"] for s in opts["source"]][:2]
owners = [None] + [o["id"] for o in opts["owner"]][:2]
fy = date(TODAY.year if TODAY.month >= 4 else TODAY.year - 1, 4, 1)
periods = [
    (None, None),
    (fy.isoformat(), TODAY.isoformat()),
    ((TODAY - timedelta(days=30)).isoformat(), TODAY.isoformat()),
]
checks = fails = 0


def tie(label, a, b, ctx):
    global checks, fails
    checks += 1
    if a != b:
        fails += 1
        print("DIFF", label, a, b, ctx)


for pj, src, own, (pa, pb) in itertools.product(projects, sources, owners, periods):
    f = {"projects": [pj] if pj else [], "sources": [src] if src else [], "sales": [own] if own else [],
         "from_date": pa, "to_date": pb}  # fmt: skip
    q = {"project": pj, "source": src, "owner": own}
    qp = q | {"period_from": pa or "2000-01-01", "period_to": pb or TODAY.isoformat()}
    ctx = (pj and pj[:6], src, own and own[:6], pa, pb)
    e1, e2, e3, e5 = (enq(c, f) for c in ("ENQ-1", "ENQ-2", "ENQ-3", "ENQ-5"))
    _, fun = rows_all("lead-funnel", qp)
    by = {r["stage"]: r for r in fun}
    tie("ENQ-1 inquiries = lead-funnel", e1["totals"]["inquiries"], sum(r["leads"] for r in fun), ctx)
    for s in e1["steps"]:
        tie(f"ENQ-1 reached {s['stage']}", s["reached"], by.get(s["stage"], {}).get("reached", 0), ctx)
    tie("ENQ-1 lost", e1["totals"]["lost"], by.get("Lost", {}).get("leads", 0), ctx)
    _, sp = rows_all("source-performance", qp)
    cs = {r["source"]: r for r in sp}
    for s in e2["sources"]:
        for k in ("leads", "visited", "converted", "booking_value"):
            tie(f"ENQ-2 {s['source']} {k}", s[k], cs.get(s["source"], {}).get(k), ctx)
    tie("ENQ-2 sources", len(e2["sources"]), len(sp), ctx)
    fu = v3("follow-ups", q)["totals"]["fu"]
    tie("ENQ-3 due today", e3["totals"]["due_today"], fu["Today"], ctx)
    tie("ENQ-3 overdue", e3["totals"]["overdue"], fu["Overdue"], ctx)
    rt = v3("response-time", qp)["totals"]
    tie("ENQ-3 bands", {b["band"]: b["n"] for b in e3["bands"]}, rt["bands"], ctx)
    tie("ENQ-3 median", e3["totals"]["median_h"], rt["median_h"], ctx)
    _, tp = rows_all("team-pipeline", q)
    tie("ENQ-5 open = team-pipeline", e5["totals"]["open"], sum(r["open"] for r in tp), ctx)
    tie("ENQ-5 booked = team-pipeline converted", e5["totals"]["booked"], sum(r["converted"] for r in tp), ctx)
    ag = v3("lead-ageing", q)["totals"]
    tie("ENQ-5 ageing bands", {b["band"]: b["n"] for b in e5["bands"]}, ag["bands"], ctx)
    tie("ENQ-5 idle 30", e5["totals"]["idle_30"], ag["idle_30"], ctx)
    ll = v3("lost-leads", q | {"period_from": pa, "period_to": pb})["totals"]
    tie("ENQ-5 lost", e5["totals"]["lost"], ll["n"], ctx)
    tie("ENQ-5 lost reasons", {r["reason"]: r["n"] for r in e5["reasons"]}, ll["reasons"], ctx)
    tie("ENQ-5 register", e5["totals"]["register"], v3("lead-register", qp)["count"], ctx)
    if src is None:  # the visit reports have no source filter
        e4 = enq("ENQ-4", f)
        vr = v3(
            "visit-register",
            {"project": pj, "owner": own, "period_from": pa or "2000-01-01", "period_to": pb or "2099-12-31"},
        )
        t = vr["totals"]
        tie("ENQ-4 visits", e4["totals"]["visits"], t["n"], ctx)
        tie("ENQ-4 completed", e4["totals"]["completed"], t["by_status"].get("Completed", 0), ctx)
        tie("ENQ-4 no-show", e4["totals"]["no_show"], t["by_status"].get("No-show", 0), ctx)
        tie("ENQ-4 visit → booking %", e4["totals"]["conversion_pct"], t["conversion_pct"], ctx)
        if own is None and pj is None:  # visit-conversion has no project or owner filter
            vc = v3("visit-conversion", {"period_from": pa or "2000-01-01", "period_to": pb or "2099-12-31"})
            tc = vc["totals"]
            tie("ENQ-4 = visit-conversion scheduled", e4["totals"]["visits"], tc["scheduled"], ctx)
            tie("ENQ-4 = visit-conversion booked", e4["totals"]["converted"], tc["converted"], ctx)
            tie("ENQ-4 = visit-conversion %", e4["totals"]["conversion_pct"], tc["conversion_pct"], ctx)
print(
    f"Q-157: {checks - fails}/{checks} ties hold over {len(projects) * len(sources) * len(owners) * len(periods)} filter sets"
)
sys.exit(1 if fails else 0)
