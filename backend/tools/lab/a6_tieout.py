"""A6 Q-160: SAL-1…5 against booking-register / sales-summary / sales-velocity / discount-register / sales-team /
booking-health (and SAL-4 leads → booked against ENQ-5) over a filter matrix. Usage: a6_tieout.py BASE_URL"""

import itertools
import os
import sys
import time
from datetime import date

import requests

API = sys.argv[1].rstrip("/") + "/api"
tok = requests.post(
    f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}, timeout=30
).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
TODAY = date.today()


def go(method, url, **kw):
    while True:
        r = requests.request(method, url, headers=H, timeout=180, **kw)
        if r.status_code != 429:
            assert r.status_code == 200, (url, kw, r.status_code, r.text[:200])
            return r.json()
        time.sleep(r.json().get("retry_after", 5))


def sal(code, f):
    return go("POST", f"{API}/powerful/sal/{code}", json={"filters": f})


def v3(key, q):
    return go("GET", f"{API}/reports/v3/{key}", params={k: v for k, v in q.items() if v} | {"page_size": 1})


meta = go("GET", f"{API}/powerful/meta")
projects = [None] + [p["id"] for p in meta["projects"]][:2]
towers = [None] + [t["id"] for t in meta["towers"]][:1]
sales_people = [None] + [s["id"] for s in meta.get("sales", [])][:1]
fy = date(TODAY.year if TODAY.month >= 4 else TODAY.year - 1, 4, 1)
periods = [(None, None), (fy.isoformat(), TODAY.isoformat()), (TODAY.replace(day=1).isoformat(), TODAY.isoformat())]
checks = fails = 0


def tie(label, a, b, ctx):
    global checks, fails
    checks += 1
    if a != b:
        fails += 1
        print("DIFF", label, a, b, ctx)


for pj, tw, sp, (pa, pb) in itertools.product(projects, towers, sales_people, periods):
    f = {
        "projects": [pj] if pj else [],
        "towers": [tw] if tw else [],
        "sales": [sp] if sp else [],
        "from_date": pa,
        "to_date": pb,
    }
    loc = {"project": pj, "tower": tw, "sales": sp}
    per = {"period_from": pa or "2000-01-01", "period_to": pb or TODAY.isoformat()}
    ctx = (pj and pj[:6], tw and tw[:6], sp and sp[:6], pa)
    s1 = sal("SAL-1", f)["totals"]
    br = v3("booking-register", loc | per | {"booking_status": "Active,Completed"})
    tie("SAL-1 bookings = booking-register live", s1["bookings"], br["count"], ctx)
    for k, c in (("booked", "agreement_value"), ("list_value", "list_value"), ("discount", "discount")):
        tie(f"SAL-1 {k} = booking-register {c}", s1[k], br["totals"][c], ctx)
    tie("SAL-1 cancelled = booking-register Cancelled", s1["cancelled"],
        v3("booking-register", loc | per | {"booking_status": "Cancelled"})["count"], ctx)  # fmt: skip
    s5 = sal("SAL-5", f)["totals"]
    hc = v3("booking-health", loc)["totals"]["health_counts"]
    tie(
        "SAL-5 bands = booking-health",
        (s5["healthy"], s5["watch"], s5["at_risk"]),
        (hc["Healthy"], hc["Watch"], hc["At risk"]),
        ctx,
    )
    if tw is None and sp is None:
        s2 = sal("SAL-2", f)
        ss = v3("sales-summary", {"project": pj} | per)["totals"]
        tie("SAL-2 units = sales-summary bookings", s2["totals"]["units"], ss["bookings"], ctx)
        tie("SAL-2 ₹ = sales-summary value", s2["totals"]["value"], ss["agreement_value"], ctx)
        tie("SAL-2 avg rate = sales-summary", s2["totals"]["avg_rate"], ss["avg_rate"], ctx)
        if pa is None:
            sv = v3("sales-velocity", {"project": pj})["totals"]
            for k in ("per_month", "months_left", "unsold"):
                tie(f"SAL-2 {k} = sales-velocity", s2["totals"][k], sv[k], ctx)
        s3 = sal("SAL-3", f)["totals"]
        dr = go("GET", f"{API}/reports/discount-register", params={"from_date": pa or "2000-01-01", "to_date": pb or TODAY.isoformat()}
                | ({"project_id": pj} if pj else {}))["totals"]  # fmt: skip
        tie("SAL-3 discount = discount-register", s3["discount"], dr["discount_paise"], ctx)
        tie("SAL-3 list = discount-register", s3["list"], dr["list_paise"], ctx)
        tie("SAL-3 bookings = discount-register", s3["bookings"], dr["bookings"], ctx)
        tie("SAL-3 % = discount-register", s3["avg_pct"], dr["pct"], ctx)
        s4 = sal("SAL-4", f)["people"]
        e5 = {
            t["owner_id"]: t
            for t in go("POST", f"{API}/powerful/enq/ENQ-5", json={"filters": {"projects": f["projects"]}})["team"]
        }
        for p in s4:
            t = e5.get(p["sales_id"])
            if t:
                tot = t["open"] + t["converted"] + t["lost"]
                tie(
                    f"SAL-4 {p['sales_person']} leads → booked = ENQ-5",
                    p["conv_pct"],
                    round(100 * t["converted"] / tot, 1) if tot else 0,
                    ctx,
                )
        if pj is None:
            st = go(
                "GET",
                f"{API}/reports/sales-team",
                params={"from_date": pa or "2000-01-01", "to_date": pb or TODAY.isoformat()},
            )
            cl = {r["user_id"]: r for r in st["rows"]}
            for p in s4:
                c = cl.get(p["sales_id"], {"bookings": 0, "sold_paise": 0, "collected_paise": 0})
                tie(f"SAL-4 {p['sales_person']} (bookings, ₹, received) = sales-team", (p["bookings"], p["booked"], p["received"]),
                    (c["bookings"], c["sold_paise"], c["collected_paise"]), ctx)  # fmt: skip
print(
    f"Q-160: {checks - fails}/{checks} ties hold over {len(projects) * len(towers) * len(sales_people) * len(periods)} filter sets"
)
sys.exit(1 if fails else 0)
