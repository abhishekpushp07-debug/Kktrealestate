"""phase-sec1 (P15 SEC1 = WPF2b) on a live-like copy, the WPF2a method (tools/lab/wpf2a_lab.py: seed / scope / run1 /
cmp are reused with the SEC1 targets). Lab copy writes: PINs, rights ticks, project scopes, the seed and the probes.
- probe: each SEC1 write called by the Owner held to one project on another project's record (closed = 404 and nothing
  written); `apply many` also by the all-projects Owner on ANOTHER COMPANY's flat (closed = 404, nothing written).
- reads: each SEC1 read as a one-project person (partner) with and without the other project's filter: closed = 404 or
  no row of the other project (its record ids / numbers); the all-projects Owner must see those rows (else "no data").
python tools/lab/sec1_lab.py seed|probe|reads|scope|run1|cmp --base URL --db DB --out F.json [--routes a,b]"""

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wpf2a_lab as W

SOON = (date.today() + timedelta(days=9)).isoformat()


def _plan(L, d):
    have = {
        a["payment_plan_id"]
        for a in L.db.payment_plan_assignments.find({"block_id": d["id"], "is_active": {"$ne": False}})
    }
    ids = sorted(
        p["id"] for p in L.db.payment_plans.find({"company_id": L.home, "is_active": True}) if p["id"] not in have
    )
    return ids[0] if ids else "none"


def _visit(L, d):
    return {
        "project_id": d["id"],
        "date": SOON,
        "slot_start": "11:00",
        "name": "Sec1 Lab",
        "phone": f"9{int(d['id'].replace('-', '')[:12], 16) % 10**9:09d}",  # the same on both copies
    }


def _cost(L, d):
    return {"flat_ids": [d["id"]], "cost": {"flat": {"mode": "fixed", "amount": max(int((d.get("price_paise") or 100000) // 100), 1000)}},
            "confirm": True}  # fmt: skip


SEC1 = {
    "plan assign": ("blocks", {}, "POST", "/payment-plan-assignments",
                    lambda L, d: {"payment_plan_id": _plan(L, d), "project_id": d["project_id"], "block_id": d["id"]},
                    lambda L, d: d.get("project_id")),
    "visit create": ("projects", {}, "POST", "/site-visits", _visit, lambda L, d: d.get("id")),
    "notice create": ("projects", {}, "POST", "/notices",
                      lambda L, d: {"title": "Sec1 lab", "body": "lab notice", "project_ids": [d["id"]]}, lambda L, d: d.get("id")),
    "apply many": ("flats", {"status": "Available"}, "POST", "/flat-cost/apply-many", _cost, lambda L, d: d.get("project_id")),
}  # fmt: skip
W.R.update(SEC1)
W.PROBED = ("plan assign", "project stage sequence", "visit create", "notice create", "apply many")
W.REUSE |= {"visit create", "notice create"}
W.COUNTED = (*W.COUNTED, "site_visits", "notices", "flat_costs", "flats")
W.RIGHTS = (*W.RIGHTS, "sales.site_visit.create", "sales.site_visit.view", "construction.notice.create",
            "reports.receivables_forecast.view", "reports.waiver_register.view", "messaging.message.view",
            "demands.register.view", "website.cms.view", "finance.waiver.view")  # fmt: skip
READS = {  # name: (path, params(L, prj), markers(L, prj) = the other project's ids / numbers)
    "credit note pdf": ("/waivers/{cn}/credit-note.pdf", lambda L, p: {}, None),
    "upcoming dues": ("/reports/upcoming-dues", lambda L, p: {"project_id": p},
                      lambda L, p: [b["booking_number"] for b in L.db.bookings.find({"project_id": p, "status": "Active"})]),
    "files": ("/files", lambda L, p: {"project_id": p}, lambda L, p: [f["id"] for f in L.db.files.find({"project_id": p})]),
    "waiver register": ("/reports/waiver-register", lambda L, p: {"project_id": p},
                        lambda L, p: [w["waiver_number"] for w in L.db.waivers.find({"project_id": p})]),
    "reminder log": ("/messaging/reminder-log", lambda L, p: {"project_id": p},
                     lambda L, p: [L.db.projects.find_one({"id": p})["name"]]),
    "demands calendar": ("/demands/calendar", lambda L, p: {"project_id": p, "month": W.TODAY[:7]}, "same"),
    "visits availability": ("/site-visits/availability", lambda L, p: {"project_id": p, "date_from": W.TODAY, "date_to": SOON}, None),
    "cms": ("/cms/banners", lambda L, p: {"project_id": p}, lambda L, p: [c["id"] for c in L.db.cms_banners.find({"project_id": p})]),
}  # fmt: skip


def get(L, who, path, params):
    st, js, _ = L.call("GET", "/api" + path, L.tok[who], params=params)
    return st, json.dumps(js, default=str) if not isinstance(js, (bytes, str)) else str(js)[:20000]


def reads(a) -> dict:
    """The Owner held to one project (mine) reads the project with the most of that read's rows (other)."""
    L = W.lab(a.base, a.db)
    names = [n for n in a.routes.split(",") if n in READS] or tuple(READS)
    rich = max(L.projects, key=lambda p: L.db.bookings.count_documents({"project_id": p}))
    if not L.db.cms_banners.find_one({"project_id": rich}):
        W.web(L, "POST", "/cms/banners", "owner", {"data": {"headline": "Sec1 lab", "project_id": rich}})
    out = []
    for name in names:
        path, params, markers = READS[name]
        other, mine = rich, next(p for p in L.projects if p != rich)
        fill = {}
        if "{cn}" in path:
            w = L.db.waivers.find_one({"company_id": L.home, "project_id": other, "cn_number": {"$ne": None}})
            if not w:
                out.append({"read": name, "verdict": "no lab record"})
                continue
            fill["cn"] = w["id"]
        p = path.format(**fill)
        mk = markers(L, other) if callable(markers) else []
        seen = get(L, "owner", p, params(L, other))
        W.set_scope(L, "owner", [mine])
        try:
            calls = {"filtered": get(L, "owner", p, params(L, other)),
                     "unfiltered": get(L, "owner", p, {k: v for k, v in params(L, other).items() if k != "project_id"})}  # fmt: skip
        finally:
            W.set_scope(L, "owner", ["*"])
        leak = {k: [m for m in mk if m and m in txt][:3] for k, (st, txt) in calls.items() if st == 200}
        sensitive = seen[0] == 200 and (markers in (None, "same") or any(m in seen[1] for m in mk))
        if not sensitive:
            verdict = "no data"
        elif markers is None:  # one record of the other project (by id): closed = not 200
            verdict = "closed" if calls["filtered"][0] != 200 else "open"
        elif markers == "same":  # totals only: open = the other project's own totals come back (and they are not empty)
            verdict = "open" if calls["filtered"] == seen and any(ch in seen[1] for ch in "123456789") else "closed"
        else:
            verdict = "open" if any(leak.values()) else "closed"
        out.append({"read": name, "path": p, "all_projects": seen[0], "markers": len(mk), "sensitive": sensitive,
                    "status": {k: v[0] for k, v in calls.items()}, "leak": leak, "verdict": verdict})  # fmt: skip
    return {"reads": out, "open": sorted({x["read"] for x in out if x["verdict"] == "open"})}


def reads_in(a) -> dict:
    """Q-1667 for the reads: 6 in-scope calls per read (all projects ×2, held to the record's project ×2, to it + one
    more ×2), status + body (no request_id), compared by `cmp` with the same part on the other copy."""
    L = W.lab(a.base, a.db)
    rich = max(L.projects, key=lambda p: L.db.bookings.count_documents({"project_id": p}))
    two = [rich, next(p for p in L.projects if p != rich)]
    calls = []
    for name, (path, params, _) in READS.items():
        fill = {}
        if "{cn}" in path:
            w = L.db.waivers.find_one(
                {"company_id": L.home, "project_id": rich, "cn_number": {"$ne": None}}, sort=[("id", 1)]
            )
            fill["cn"] = w["id"]
        p = path.format(**fill)
        for sc in (["*"], ["*"], [rich], [rich], two, two):
            W.set_scope(L, "owner", sc)
            st, js, _ = L.call("GET", "/api" + p, L.tok["owner"], params=params(L, rich))
            W.set_scope(L, "owner", ["*"])
            body = W.rid(js) if isinstance(js, dict) else {"raw_len": len(js) if isinstance(js, (bytes, str)) else js}
            body = json.loads(
                re.sub(r"\?exp=[^\"]*", "?<signed>", json.dumps(body, default=str))
            )  # a signed link's expiry
            calls.append(
                {
                    "route": name,
                    "id": p,
                    "who": f"owner {len(sc) if sc != ['*'] else 'all'}",
                    "status": st,
                    "body": body,
                }
            )
    return {"calls": calls, "n": len(calls)}


def cross_company(a) -> dict:
    """apply many by the all-projects Owner on another company's Available flat: closed = 404 and nothing written."""
    L = W.lab(a.base, a.db)
    f = L.db.flats.find_one({"company_id": {"$ne": L.home}, "status": "Available"}, {"_id": 0})
    if not f:
        return {"result": "no other company's flat"}
    before = L.db.flats.find_one({"id": f["id"]}, {"_id": 0}), L.db.flat_costs.count_documents({"flat_id": f["id"]})
    st, js = W.web(L, "POST", "/flat-cost/apply-many", "owner", _cost(L, f))
    after = L.db.flats.find_one({"id": f["id"]}, {"_id": 0}), L.db.flat_costs.count_documents({"flat_id": f["id"]})
    return {"status": st, "code": js.get("code"), "detail": str(js.get("detail"))[:160], "written": before != after,
            "verdict": "closed" if st == 404 and before == after else "open"}  # fmt: skip


def main():
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("seed", "probe", "reads", "cross", "scope", "run1", "reads_in", "cmp"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--routes", default="")
    a = ap.parse_args()
    if a.part != "cmp":
        from tools._env import bind_db

        bind_db(a.db)
    fn = {"reads": reads, "cross": cross_company, "reads_in": reads_in}.get(a.part) or getattr(W, a.part)
    R_ = fn(a)
    Path(a.out).write_text(json.dumps(R_, indent=1, default=str))
    print(json.dumps({k: v for k, v in R_.items() if k not in ("differences", "calls")}, default=str)[:4000])


if __name__ == "__main__":
    main()
