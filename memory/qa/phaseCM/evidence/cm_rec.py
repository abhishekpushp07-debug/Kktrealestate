# CM timeline recorder: pytest plugin (-p cm_rec, PYTHONPATH=/root/cm). Patches tools.connection_matrix in memory only.
import json
import os
import time
from datetime import UTC, datetime

from pymongo import MongoClient

import tools.connection_matrix as cm

OUT = os.environ["CM_OUT"]
_fh = open(os.path.join(OUT, "timeline.jsonl"), "a")
_db = MongoClient(os.environ["MONGO_URL"])[os.environ["KKT_TEST_DB"]]
T0 = time.monotonic()
ST = {"action": None, "phase": None}


def log(ev, **kw):
    kw.update(ev=ev, t=round(time.monotonic() - T0, 3), wall=datetime.now(UTC).isoformat(), action=ST["action"], phase=ST["phase"])
    _fh.write(json.dumps(kw, default=str) + "\n")
    _fh.flush()


def dbcount():
    q = {"is_active": {"$ne": False}, "deleted_at": None, "status": {"$nin": ["Cancelled"]}}
    newest = _db.bookings.find({}, {"_id": 0, "id": 1, "booking_number": 1, "created_at": 1}).sort("created_at", -1).limit(2)
    return {"db_bookings": _db.bookings.count_documents(q), "db_all": _db.bookings.estimated_document_count(), "db_newest": list(newest)}


_call = cm.Api.call


def call(self, method, path, body=None, ok=(200, 201), **params):
    t = time.monotonic()
    r = _call(self, method, path, body, ok, **params)
    ms = round((time.monotonic() - t) * 1000)
    if method != "GET" or path in ("/dashboard/home", "/dashboard/widgets", "/admin/ops/after-commit/drain"):
        ex = {}
        if method == "POST" and path == "/bookings":
            j = r.json()
            ex = {"bid": j.get("id"), "bno": j.get("booking_number"), "flat": j.get("flat_id"), "created_at": j.get("created_at")}
        if path == "/dashboard/home":
            tt = r.json()["totals"]
            ex = {"bookings": tt["bookings"], "agreement": tt["agreement_paise"], "available": tt["available"],
                  "etag": r.headers.get("etag"), "age": r.headers.get("age"), "xc": r.headers.get("x-cache")}
        if path == "/admin/ops/after-commit/drain":
            ex = {"resp": r.text[:300]}
        log("http", m=method, p=path, st=r.status_code, ms=ms, **ex)
    return r


cm.Api.call = call

_settled = cm._settled


def settled(api, c, cap_s=30.0):
    ST["phase"] = "baseline"
    log("settled_start", **dbcount())
    t = time.monotonic()
    out = _settled(api, c, cap_s)
    log("settled_end", s=round(time.monotonic() - t, 2), home=out.get("home_widgets"), status=out.get("status_counters"), **dbcount())
    ST["phase"] = "act"
    return out


cm._settled = settled

_ra = cm.run_action


def run_action(api, w, name, setup, act, spec):
    ST["action"], ST["phase"] = name, "setup"
    log("action_start", **dbcount())

    def setup2(w_):
        c = setup(w_)
        log("setup_end", bid=c.get("bid"), fid=c.get("fid"), **dbcount())
        return c

    def act2(w_, c):
        log("act_start")
        try:
            return act(w_, c)
        finally:
            log("act_end", **dbcount())
            ST["phase"] = "after"

    cells = _ra(api, w, name, setup2, act2, spec)
    reds = [[s, bad] for a, s, st, _t, _b, _a, bad in cells if st == "red"]
    log("action_end", reds=reds, **dbcount())
    ST["phase"] = None
    return cells


cm.run_action = run_action

_run = cm.run


def run(base, headers, only=None):
    start = datetime.now(UTC).isoformat()
    log("run_start", **dbcount())
    try:
        return _run(base, headers, only)
    finally:
        log("run_end", **dbcount())
        rows = list(_db.bookings.find({"created_at": {"$gte": start}}, {"_id": 0, "id": 1, "booking_number": 1, "created_at": 1, "created_by": 1,
                    "flat_id": 1, "block_name": 1, "project_name": 1, "agreement_value_paise": 1, "remarks": 1, "status": 1, "lead_id": 1,
                    "customer_name": 1, "from_hold": 1, "booking_date": 1}).sort("created_at", 1))
        with open(os.path.join(OUT, "bookings_created.json"), "w") as fh:
            json.dump(rows, fh, indent=1, default=str)
        ids = [r["id"] for r in rows]
        aud = list(_db.audit_logs.find({"entity_id": {"$in": ids}}, {"_id": 0}).sort("created_at", 1))
        with open(os.path.join(OUT, "bookings_audit.json"), "w") as fh:
            json.dump(aud, fh, indent=1, default=str)
        jobs = list(_db.job_runs.find({}, {"_id": 0}).sort([("_id", -1)]).limit(200))
        with open(os.path.join(OUT, "job_runs.json"), "w") as fh:
            json.dump(jobs, fh, indent=1, default=str)


cm.run = run
