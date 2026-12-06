"""B2 Q-169 lab: build (copy preview reference data + multiply audit rows to ≥1 M, 30 % into the archive) / time."""

import os
import statistics
import sys
import time
import uuid
from datetime import datetime, timedelta

import requests
from pymongo import ASCENDING, DESCENDING, MongoClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
CLI = MongoClient(os.environ["MONGO_URL"])
SRC = CLI[os.environ["DB_NAME"]]
REF = ["users", "roles", "projects", "blocks", "flats", "bookings", "customers", "leads", "payments", "companies",
       "user_roles", "settings", "company_settings"]  # fmt: skip
HIST = [
    ([("company_id", ASCENDING), ("created_at", DESCENDING), ("id", DESCENDING)], "hist_cid_at_id"),
    ([("actor_id", ASCENDING), ("created_at", DESCENDING)], "hist_actor_at"),
    ([("module_name", ASCENDING), ("created_at", DESCENDING)], "hist_module_at"),
    ([("record_label", ASCENDING)], "hist_record_label"),
]


def index_time(coll) -> float:
    t = time.perf_counter()
    for keys, name in HIST:
        coll.create_index(keys, name=name)
    return round(time.perf_counter() - t, 2)


def build(dst: str):
    CLI.drop_database(dst)
    d = CLI[dst]
    for c in REF:
        docs = list(SRC[c].find({}))
        if docs:
            d[c].insert_many(docs)
    rows = list(SRC.audit_logs.find({}, {"_id": 0}))
    d.audit_logs.insert_many([dict(r) for r in rows])
    print(f"preview-size copy: {len(rows)} rows · history index build {index_time(d.audit_logs)} s")
    for _k, name in HIST:
        d.audit_logs.drop_index(name)
    target, n, k = 1_000_000, len(rows), 0
    while d.audit_logs.estimated_document_count() + d.audit_logs_archive.estimated_document_count() < target:
        k += 1
        batch = []
        for r in rows:
            x = dict(r)
            x["id"] = str(uuid.uuid4())
            try:
                x["created_at"] = (datetime.fromisoformat(r["created_at"]) - timedelta(days=7 * k)).isoformat()
            except (TypeError, ValueError):
                pass
            batch.append(x)
        (d.audit_logs_archive if k % 10 < 3 else d.audit_logs).insert_many(batch, ordered=False)
    for c in ("audit_logs", "audit_logs_archive"):
        d[c].create_index([("entity_type", ASCENDING), ("entity_id", ASCENDING), ("created_at", DESCENDING)])
    hot, arch = d.audit_logs.estimated_document_count(), d.audit_logs_archive.estimated_document_count()
    size = round(
        (d.command("collstats", "audit_logs")["size"] + d.command("collstats", "audit_logs_archive")["size"]) / 1e6
    )
    print(f"lab: {hot:,} hot + {arch:,} archive = {hot + arch:,} rows ({size} MB) from {n} real rows × {k + 1}")
    print(
        f"history index build at full size: hot {index_time(d.audit_logs)} s · archive {index_time(d.audit_logs_archive)} s"
    )


def p(xs):
    xs = sorted(xs)
    return round(statistics.median(xs), 1), round(xs[int(0.95 * (len(xs) - 1))], 1)


def timed(base, h, params, n=30):
    out = []
    for _ in range(n):
        t = time.perf_counter()
        r = requests.get(f"{base}/api/history", params=params, headers=h, timeout=60)
        out.append((time.perf_counter() - t) * 1000)
        assert r.status_code == 200, r.text[:200]
    return p(out), len(r.json()["items"])


def run(dst: str, base: str):
    tok = requests.post(
        f"{base}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}
    )
    h = {"Authorization": f"Bearer {tok.json()['access_token']}"}
    bn = CLI[dst].bookings.find_one({"booking_number": {"$exists": True}})["booking_number"]
    for label, params in (
        ("first page", {"limit": 50}),
        ("filtered page (Booking + edited)", {"limit": 50, "modules": "Booking", "kinds": "edited"}),
        (
            "filtered page (one person)",
            {"limit": 50, "people": CLI[dst].users.find_one({"email": "admin@kkt.in"})["id"]},
        ),
        (f"record search {bn} (hot + archive)", {"limit": 50, "q": bn}),
        ("first page incl. archive", {"limit": 50, "archive": "true"}),
    ):
        (p50, p95), n = timed(base, h, params)
        print(f"Q-169 {label}: p50 {p50} ms · p95 {p95} ms · {n} rows (n=30)")
    t = time.perf_counter()
    cur, pages = None, 0
    while pages < 20:
        r = requests.get(
            f"{base}/api/history", params={"limit": 100, **({"cursor": cur} if cur else {})}, headers=h
        ).json()
        pages += 1
        if not (cur := r["next_cursor"]):
            break
    print(f"deep paging: 20 pages × 100 in {round((time.perf_counter() - t) * 1000)} ms")


if __name__ == "__main__":
    build(sys.argv[2]) if sys.argv[1] == "build" else run(sys.argv[2], sys.argv[3])
