"""phase-HA lab (scratch copies only): JRN-772. Two servers on ONE lab DB (main, ha): every sampled History row's
"around" must be byte-identical when its ±30 min window holds ≤ 300 rows of that person; the latency A/B rides along.
python tools/lab/ha_around_ab.py --a URL --b URL --db DB --out F.json"""

import argparse
import json
import os
import random
import sys
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import requests
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import Lab
from oa2r4_burst import p95


def window_rows(raw, rid: str) -> int:
    """The person's raw rows in the clicked row's ±30 min window (hot + archive): a difference is allowed only above 300."""
    r = raw.audit_logs.find_one({"id": rid}) or raw.audit_logs_archive.find_one({"id": rid})
    t = datetime.fromisoformat(r["created_at"])
    q = {
        "actor_id": r.get("actor_id"),
        "created_at": {
            "$gte": (t - timedelta(minutes=30)).isoformat(),
            "$lte": (t + timedelta(minutes=30)).isoformat(),
        },
    }
    return raw.audit_logs.count_documents(q) + raw.audit_logs_archive.count_documents(q)


def seed_quiet(raw, rnd: random.Random, n: int) -> list[str]:
    """Scratch copy only: n real rows cloned into quiet 2019 days, k = 1..300 rows each (300, 299, 150, 1 always); returns a clicked id per day."""
    base = list(raw.audit_logs.aggregate([{"$sample": {"size": n}}, {"$project": {"_id": 0}}]))
    sizes = [300, 299, 150, 1] + [rnd.randint(1, 300) for _ in range(n - 4)]
    day0, clicked = datetime(2019, 1, 1, 12, tzinfo=UTC), []
    for d, (row, k) in enumerate(zip(base, sizes)):
        docs = [
            {**row, "id": str(uuid.uuid4()), "created_at": (day0 + timedelta(days=d, seconds=5 * j)).isoformat()}
            for j in range(k)
        ]
        raw.audit_logs.insert_many(docs)
        clicked.append(rnd.choice(docs)["id"])
    return clicked


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=300)
    a = ap.parse_args()
    assert a.db not in ("test_database", "kkt_volume")
    L = Lab(a.a, a.db)
    L.people(("owner",))
    h = {"Authorization": "Bearer " + L.tok["owner"]}
    raw = MongoClient(os.environ["MONGO_URL"])[a.db]
    colls = [raw.audit_logs, raw.audit_logs_archive]
    rnd = random.Random(7)
    hour = {}  # (actor, "YYYY-MM-DDTHH") -> rows; a ±30 min window spans at most 2 hours
    for c in colls:
        for g in c.aggregate(
            [{"$group": {"_id": {"a": "$actor_id", "h": {"$substr": ["$created_at", 0, 13]}}, "n": {"$sum": 1}}}]
        ):
            k = (g["_id"]["a"], g["_id"]["h"])
            hour[k] = hour.get(k, 0) + g["n"]

    def quiet(k: tuple) -> bool:
        h = datetime.fromisoformat(k[1] + ":00:00+00:00")
        near = [(h + timedelta(hours=d)).strftime("%Y-%m-%dT%H") for d in (-1, 0, 1)]
        return sum(hour.get((k[0], x), 0) for x in near) <= 300

    keys = [k for k in hour if k[1] and quiet(k)]
    small = []  # ±30 min of a row in a quiet hour sits inside 3 hours holding <= 300 rows
    for who, hh in rnd.sample(keys, min(a.n, len(keys))):
        q = {"actor_id": who, "created_at": {"$gte": hh, "$lt": hh + "~"}}
        r = raw.audit_logs.find_one(q, {"_id": 0, "id": 1}) or raw.audit_logs_archive.find_one(q, {"_id": 0, "id": 1})
        small.append(r["id"])
    small += seed_quiet(raw, rnd, a.n)
    large = []
    for c in colls:
        for r in c.aggregate([{"$sample": {"size": 300}}, {"$project": {"_id": 0, "id": 1}}]):
            if len(large) < 100 and window_rows(raw, r["id"]) > 300:
                large.append(r["id"])
    # HA-r1: sign-in entries too (known person = user_id set; Unknown = no user_id)
    known = [
        r["id"]
        for r in raw.login_events.aggregate(
            [
                {"$match": {"user_id": {"$ne": None}, "account_id": {"$exists": False}}},
                {"$sample": {"size": 100}},
                {"$project": {"_id": 0, "id": 1}},
            ]
        )
    ]
    unknown = [
        r["id"]
        for r in raw.login_events.aggregate(
            [
                {"$match": {"user_id": None, "account_id": {"$exists": False}}},
                {"$sample": {"size": 50}},
                {"$project": {"_id": 0, "id": 1}},
            ]
        )
    ]
    sample, is_large, is_login = small + large + known + unknown, set(large), set(known + unknown)
    same, diff, other, ms = 0, [], {}, {"a": [], "b": [], "a_large": [], "b_large": [], "a_login": [], "b_login": []}
    gained, logins = 0, {"known_ok": 0, "unknown_only_itself": 0, "bad": []}
    sa, sb = requests.Session(), requests.Session()
    for k, rid in enumerate(sample):
        order = (("a", sa, a.a), ("b", sb, a.b)) if k % 2 == 0 else (("b", sb, a.b), ("a", sa, a.a))
        got, tag = {}, "_large" if rid in is_large else "_login" if rid in is_login else ""
        for name, s, base in order:
            t0 = time.perf_counter()
            r = s.get(f"{base}/api/history/{rid}/around", headers=h, timeout=60)
            ms[name + tag].append((time.perf_counter() - t0) * 1000)
            got[name] = (r.status_code, r.content)
        if got["a"][0] != 200 or got["b"][0] != 200:
            if got["a"][0] == got["b"][0]:
                same += rid not in is_login  # the same refusal (its request_id differs)
            else:
                other[rid] = (got["a"][0], got["b"][0])
            continue
        ia, ib = json.loads(got["a"][1])["items"], json.loads(got["b"][1])["items"]
        me = next((x for x in ib if x["id"] == rid), None)
        one_person = me is not None and all(
            x["person"]["id"] == me["person"]["id"] for x in ib
        )  # System rows: one id, many job names
        if rid in is_login:
            ok = me is not None and (ib == [me] if rid in unknown else one_person)
            logins["unknown_only_itself" if rid in unknown else "known_ok"] += ok
            if not ok:
                logins["bad"].append(rid)
        elif got["a"] == got["b"] and rid not in is_large:
            same += 1
        else:
            extra = [x for x in ib if x["id"] not in {y["id"] for y in ia}]
            gained += sum(x["kind"] == "login" for x in extra)
            diff.append({"id": rid, "large": rid in is_large, "has_clicked": me is not None, "one_person": one_person,
                         "b_rows": len(ib), "added_logins": sum(x["kind"] == "login" for x in extra),
                         "added_other": sum(x["kind"] != "login" for x in extra) if rid not in is_large else None})  # fmt: skip
    R = {
        "sampled_small": len(small),
        "sampled_large": len(large),
        "byte_identical": same,
        "different": diff,
        "status_differs": other,
        "p50_ms": {k: round(sorted(v)[len(v) // 2], 2) for k, v in ms.items() if v},
        "p95_ms": {k: round(p95(v), 2) for k, v in ms.items() if v},
    }
    R["p95_change_pct_small"] = round(100 * (R["p95_ms"]["b"] / R["p95_ms"]["a"] - 1), 1)
    R["p95_change_pct_large"] = round(100 * (R["p95_ms"]["b_large"] / R["p95_ms"]["a_large"] - 1), 1) if large else None
    R["large_missing_clicked"] = sum(1 for d in diff if not d.get("has_clicked", True))
    R["small_not_identical"] = len(small) - same  # HA-r1: these must be windows that gained the person's own sign-ins
    R["large_over_301"] = sum(1 for d in diff if d["b_rows"] > 301)
    R["small_gained_only_own_logins"] = all(d["one_person"] and d["added_other"] == 0 for d in diff if not d["large"])
    R |= {
        "login_rows_added": gained,
        "logins": logins,
        "sampled_login_known": len(known),
        "sampled_login_unknown": len(unknown),
    }
    R["p95_change_pct_login"] = round(100 * (R["p95_ms"]["b_login"] / R["p95_ms"]["a_login"] - 1), 1) if known else None
    R["PASS"] = (not other and R["large_missing_clicked"] == 0 and R["large_over_301"] == 0 and R["small_gained_only_own_logins"]
                 and not logins["bad"] and all(d["one_person"] for d in diff))  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps(R)[:600])
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
