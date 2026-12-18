"""S8 truth harness (REQ-658/659): golden snapshots of every main read endpoint, compared field by field.
  python tools/golden.py dump --base http://127.0.0.1:8061 --db kkt_golden_a --out a.json.gz
  python tools/golden.py diff a.json.gz b.json.gz      (exit 1 on any changed or missing value; added fields are listed)
Volatile fields (clock, timings, ids of generated jobs) are dropped; row order is kept."""

import argparse
import gzip
import io
import json
import os
import re
import sys
import time

import httpx
from pymongo import MongoClient

AS_OF = "2026-11-20"
DROP = {"generated_at", "stamp", "took_ms", "request_id", "hours_left", "computed_at", "business_hour", "data_age_s",
        "greeting_date", "unread_notifications", "server_time", "uptime_s", "cache", "cached", "cache_hit", "etag", "version_stamp",
        "data_stamp", "built_at", "started_at", "finished_at", "elapsed_ms", "ms", "as_of_now", "now", "pid",
        "catalogue_version", "ledger_rebuilt_at", "book_id", "job_id", "expires_at", "download_url", "url"}  # fmt: skip
VOLATILE_TEXT = re.compile(
    r"verify [0-9A-F]{10}|(Generated|Printed|Prepared)[^\n]*|\d{1,2}:\d{2}(:\d{2})?\s*(AM|PM|am|pm|IST)?"
)
PAGE_NO = re.compile(r"Page \d+ of \d+")
MASTERS = ("floor-plan-templates", "plc-types", "spec-categories", "spec-items", "room-types", "area-types",
           "flat-types", "block-types", "amenities", "construction-stages", "payment-plans", "charge-types",
           "parking-slot-types", "payment-modes", "bank-accounts", "document-types", "allocation-categories",
           "hold-reasons")  # fmt: skip
SCREENS = ["/api/home/bundle", "/api/home/bundle?period=fy", "/api/dashboard/home", "/api/dashboard", "/api/dashboard/widgets", "/api/bootstrap",
           "/api/catalogues", "/api/projects", "/api/customers", "/api/customers?page=2", "/api/customers?page_size=100", "/api/customers/segments",
           "/api/bookings", "/api/bookings?page=2", "/api/payments/demands", "/api/demands/register",
           "/api/demands/kpis", "/api/bookings/agreement-desk/list", "/api/reports/upcoming-dues",
           "/api/reports/demand-vs-collection", "/api/universal/meta", "/api/universal/hub-figures",
           "/api/me/home-layout"] + [f"/api/master/{m}" for m in MASTERS]  # fmt: skip
BOOKING = ("", "/ledger", "/ledgers", "/schedule", "/plan-timeline", "/actions", "/agreement", "/refunds")
CUSTOMER = ("", "/panels", "/summary", "/timeline", "/payments", "/ledgers", "/member-cards", "/events")
PROJECT = ("", "/summary", "/structure", "/tower-sales", "/setup", "/plans", "/pricing-setup")
ORDER: list[str] = []
# EXPECTED order change (root-approved, 5S S2): top-20 Pending cheques were sorted by instrument.date only, so tied
# dates picked a different 20 on each run; a tiebreaker now fixes the 20. Reported as expected, never as a difference.
KNOWN_TIES = (
    "$./api/dashboard/widgets.body.pending_cheques.items",
    "$./api/dashboard/widgets.body.pending_cheques.amount",
)


def norm(v):
    if isinstance(v, dict):  # ledger rows are rebuilt at start-up with fresh ids: the row's seq is its identity
        led = "seq" in v and "jama_paise" in v
        return {k: norm(x) for k, x in v.items() if k not in DROP and not (led and k == "id")}
    if isinstance(v, list):
        return [norm(x) for x in v]
    return v


def pdf_text(b: bytes) -> list[str]:
    from pypdf import PdfReader

    lines = []  # every line of the book, sorted: tied rows may move across pages without changing a figure
    for p in PdfReader(io.BytesIO(b)).pages:
        lines += [ln.strip() for ln in PAGE_NO.sub("", VOLATILE_TEXT.sub("", p.extract_text() or "")).splitlines()]
    return sorted(
        {ln for ln in lines if ln and not ln.isdigit()}
    )  # unique lines: page headers / numbers repeat per page


def dump(base, dbn, out):
    from _env import DEMO_PASSWORD  # script-only (tools/ is sys.path[0]); `import tools.golden` needs no _env

    db = MongoClient(os.environ["MONGO_URL"])[dbn]
    h = {
        "X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local"),
        "x-as-of": AS_OF,
    }
    c = httpx.Client(base_url=base, timeout=300, headers=h)
    tok = c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD}).json()["access_token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    res = {}

    def get(path, key=None, method="GET", body=None):
        t0 = time.perf_counter()
        r = c.request(method, path, json=body)
        try:
            res[key or path] = {"status": r.status_code, "body": norm(r.json())}
        except ValueError:
            res[key or path] = {"status": r.status_code, "bytes": len(r.content)}
        return r, (time.perf_counter() - t0) * 1000

    for p in SCREENS:
        get(p)
    bks = [b["id"] for b in db.bookings.find({}, {"id": 1}).sort("id", 1).limit(6)]
    bks += [b["id"] for b in db.bookings.find({"status": {"$ne": "Active"}}, {"id": 1}).sort("id", 1).limit(2)]
    for b in bks:
        for s in BOOKING:
            get(f"/api/bookings/{b}{s}", key=f"booking[{bks.index(b)}]{s}")
    cus = [x["id"] for x in db.customers.find({}, {"id": 1}).sort("id", 1).limit(6)]
    for i, cid in enumerate(cus):
        for s in CUSTOMER:
            get(f"/api/customers/{cid}{s}", key=f"customer[{i}]{s}")
    prj = [x["id"] for x in db.projects.find({}, {"id": 1}).sort("id", 1)]
    for i, pid in enumerate(prj):
        for s in PROJECT:
            get(f"/api/projects/{pid}{s}", key=f"project[{i}]{s}")
    # A3-0: inventory API golden (old paths) over a filter matrix
    for i, pid in enumerate(prj):
        get(f"/api/inventory/summary?project_id={pid}", key=f"inv/summary[{i}]")
        for st in ("", "&status=Available", "&status=Hold", "&status=Booked", "&status=Blocked", "&hold_expiring=true"):
            get(f"/api/flats?project_id={pid}&page_size=200{st}", key=f"inv/flats[{i}]{st}")
        for j, b in enumerate(db.blocks.find({"project_id": pid}, {"id": 1}).sort("id", 1).limit(3)):
            get(f"/api/blocks/{b['id']}/grid", key=f"inv/grid[{i}][{j}]")
            get(f"/api/flats?block_id={b['id']}&page_size=200", key=f"inv/flats-block[{i}][{j}]")
    for k in ("hold-register", "landowner-share"):
        get(f"/api/inventory/reports/{k}", key=f"inv/{k}")
    # A3-0: booking money golden: the wizard's price quote and save for a fixed set of flats (scratch DB copy)
    cust = db.customers.find_one({}, {"id": 1}, sort=[("id", 1)])
    for i, f in enumerate(
        db.flats.find({"status": "Available", "is_active": True, "cost": {"$type": "object"}}, {"id": 1})
        .sort("id", 1)
        .limit(4)
    ):
        cost = c.get(f"/api/flat-cost/{f['id']}").json()
        res[f"money/cost[{i}]"] = {"status": 200, "body": norm(cost)}
        t = (cost or {}).get("totals") or {}
        body = {"discount_mode": "total", "discount_total": 0, "p5": 0}
        if isinstance(t.get("flat"), int):
            body["locked"] = {"flat_value": t["flat"]}
        get(f"/api/flat-cost/{f['id']}/price", key=f"money/quote[{i}]", method="POST", body=body)
        r, _ = get("/api/bookings", key=f"money/save[{i}]", method="POST",
                   body={"flat_id": f["id"], "customer_id": cust["id"], "booking_date": AS_OF, "price": body})  # fmt: skip
        bid = r.json().get("id") if r.status_code in (200, 201) else None
        if bid:
            for s in ("/ledger", "/schedule"):
                get(f"/api/bookings/{bid}{s}", key=f"money/booking[{i}]{s}")
    get("/api/reports/v3", key="v3/hub")
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from reports_v3.registry import REGISTRY

    for k in sorted(REGISTRY):
        get(f"/api/reports/v3/{k}?page_size=2000", key=f"v3/{k}")
        if prj:
            get(f"/api/reports/v3/{k}?project={prj[0]}&page_size=2000", key=f"v3/{k}?project0")
    meta = c.get("/api/universal/meta").json()
    for pk in meta.get("presets", {}):
        get("/api/universal/run", key=f"universal/run:{pk}", method="POST", body={"preset": pk, "filters": {}})
    for s in meta.get("sections", []):
        get("/api/universal/run", key=f"universal/section:{s['key']}", method="POST",
            body={"sections": [s["key"]], "filters": {}})  # fmt: skip
    for k in ("company-summary", "tower-complete", "dues-list", "method-analysis"):
        get(f"/api/universal/reports/{k}", key=f"universal/report:{k}", method="POST", body={"filters": {}})
    bk = c.post("/api/universal/books", json={"preset": "company", "format": "pdf", "filters": {}})
    if bk.status_code in (200, 202):
        bid = bk.json()["id"]
        for _ in range(300):
            j = c.get(f"/api/universal/books/{bid}").json()
            if j.get("status") in ("done", "failed"):
                break
            time.sleep(1)
        f = c.get(f"/api/universal/books/{bid}/file")
        res["book:company.pdf"] = {
            "status": f.status_code,
            "pages": pdf_text(f.content) if f.content[:4] == b"%PDF" else None,
        }
    if bks:
        f = c.get(f"/api/bookings/{bks[0]}/statement.pdf")
        res["booking[0]/statement.pdf"] = {
            "status": f.status_code,
            "pages": pdf_text(f.content) if f.content[:4] == b"%PDF" else None,
        }
    with gzip.open(out, "wt") as fh:
        json.dump(res, fh, sort_keys=True, default=str)
    print(f"dumped {len(res)} responses -> {out}; non-200: {sorted(k for k, v in res.items() if v['status'] != 200)}")


def walk(a, b, path, diffs, added):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k not in b:
                diffs.append(f"{path}.{k}: missing in new")
            else:
                walk(a[k], b[k], f"{path}.{k}", diffs, added)
        added += [f"{path}.{k}" for k in b if k not in a]
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) == len(b) and a != b:
            key = lambda x: json.dumps(x, sort_keys=True, default=str)  # noqa: E731
            if sorted(map(key, a)) == sorted(map(key, b)):  # same rows; only ties in the sort order moved
                ORDER.append(path)
                return
        if len(a) != len(b):
            diffs.append(f"{path}: {len(a)} rows -> {len(b)} rows")
        for i, (x, y) in enumerate(zip(a, b, strict=False)):
            walk(x, y, f"{path}[{i}]", diffs, added)
    elif a != b:
        diffs.append(f"{path}: {json.dumps(a, default=str)[:120]} -> {json.dumps(b, default=str)[:120]}")


def renorm(res):  # the current rules also apply to dumps recorded before a rule was added
    for v in res.values():
        if "body" in v:
            v["body"] = norm(v["body"])
        if v.get("pages"):
            v["pages"] = sorted({VOLATILE_TEXT.sub("", ln).strip() for ln in v["pages"]} - {""})
    return res


def shape(d):
    return re.sub(r"\[\d+\]", "[*]", d.split(": ")[0])


def diff(fa, fb, noise_file=None):
    a, b = (renorm(json.load(gzip.open(f, "rt"))) for f in (fa, fb))
    diffs, added = [], []
    walk(a, b, "$", diffs, added)
    noise = set(json.load(open(noise_file))) if noise_file and os.path.exists(noise_file) else set()
    noisy = [d for d in diffs if shape(d) in noise or d.startswith(KNOWN_TIES)]
    diffs = [d for d in diffs if not (shape(d) in noise or d.startswith(KNOWN_TIES))]
    print(
        f"known-noisy paths skipped: {len(noise)} ({len(noisy)} values incl. expected pending-cheques order) - {noise_file}"
    )
    for d in diffs[:200]:
        print("DIFF", d)
    for d in added[:50]:
        print("ADDED", d)
    for d in ORDER:
        print("ORDER-ONLY (same rows, tied sort keys)", d)
    by = {}
    for d in diffs:
        k = d[2:].split(".body")[0].split(".pages")[0]
        by[k] = by.get(k, 0) + 1
    for k, n in sorted(by.items(), key=lambda x: -x[1]):
        print(f"  {n:6d}  {k}")
    print(
        f"{len(a)} responses compared: {len(diffs)} differences, {len(added)} added fields, {len(ORDER)} order-only lists"
    )
    return 1 if diffs else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["dump", "diff", "noise"])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--base")
    ap.add_argument("--db")
    ap.add_argument("--out")
    x = ap.parse_args()
    if x.cmd == "noise":  # paths that differ between two runs of the SAME code (clock / generated ids / tie order)
        a, b = (json.load(gzip.open(f, "rt")) for f in x.files[:2])
        d = []
        walk(a, b, "$", d, [])
        json.dump(sorted({shape(y) for y in d}), open(x.files[2], "w"), indent=1)
        print(f"noise: {len({shape(y) for y in d})} paths ({len(d)} values) -> {x.files[2]}")
        sys.exit(0)
    if x.cmd == "dump":
        from _env import scratch_only

        scratch_only(x.base, x.db)
    sys.exit(dump(x.base, x.db, x.out) if x.cmd == "dump" else diff(*x.files))
