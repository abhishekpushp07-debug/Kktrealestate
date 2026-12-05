"""R7 (from r6_boot): Release-6 boot check on a live-like Release-5 copy (a lab copy, never the preview).
1. The Release-5 build boots the Release-4 live-like copy as live did (stamping → enforce → sweep): that is live today.
2. Release 5 boots it once more (control: what a plain restart writes). 3. This build boots it as production would
(production host, sign-up OFF): stamping stays done, 0 company-less, enforce stays, sweep green, KKT's screens read the
same as under Release 5 (wording + money), create-company unreachable, and no business-data write beyond what the
Release-5 restart itself writes (per-collection hashes).
python tools/lab/r6_boot.py --src kkt_r5_src --base-tree /tmp/wt_phase-release-5 --out F.json"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

import httpx
from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
from mc1_stamp_lab import checksum, env_for, missing, restore  # noqa: E402
from mc1d_identity import diff, snap  # noqa: E402
from r3_speed_ab import BYPASS, login  # noqa: E402
from r5_boot import serve, stop, tied  # noqa: E402

DST = "kkt_bk2_boot"
PROD_HOST = "https://billpe.com"  # R7: run as production


def hashes(db) -> dict:
    out = {}
    for c in sorted(db.list_collection_names()):
        h = hashlib.sha256()
        n = 0
        for d in db[c].find({}, {"_id": 0}).sort([("_id", 1)]):
            h.update(json.dumps(d, sort_keys=True, default=str).encode())
            n += 1
        out[c] = (h.hexdigest()[:16], n)
    return out


def changed(a, b) -> list:
    return sorted(c for c in set(a) | set(b) if a.get(c) != b.get(c))


def prod_env():
    env = {**env_for(DST), "ERP_PUBLIC_URL": PROD_HOST, "COMPANY_SIGNUP_ENABLED": "preview", "MC1_SWEEP_S": "5"}
    env.pop("MC1_STAMP")
    env["MC1_STAMP_BACKUP"] = "local"
    env["DEMO_AUTO_REFRESH"] = "true"  # R7 / DR-off: whatever this says, billpe.com never starts the demo loop
    for k in ("SITEPE_CLIENT_KEY", "SITEPE_BASE_URL"):
        env.pop(k, None)  # absent-safe: no key, no address
    return env


def wait_stamp(db):
    st = {}
    for _ in range(600):
        st = (db.platform_settings.find_one({"key": "mc1_stamp"}) or {}).get("value") or {}
        if st.get("state") in ("done", "failed", "partial"):
            break
        time.sleep(2)
    return {k: st.get(k) for k in ("state", "stamped", "failed", "backup", "cutover", "at")}


def wait_sweep(db, after_runs=0):
    sw = {}
    for _ in range(60):
        sw = (db.platform_settings.find_one({"key": "mc1_sweep"}) or {}).get("value") or {}
        if (sw.get("runs") or 0) >= after_runs + 2:
            break
        time.sleep(2)
    return {k: sw.get(k) for k in ("state", "runs", "found", "at")}


def lapse(db):
    """As on a redeploy: the stopped process's leader leases run out before the new one can lead (≤ KKT_LEASE_TTL)."""
    from datetime import UTC, datetime

    for _ in range(90):
        now = datetime.now(UTC).replace(tzinfo=None)
        live = [
            e
            for x in db.locks.find({}, {"_id": 0, "expires_at": 1})
            if isinstance(e := x.get("expires_at"), datetime) and e > now
        ]
        if not live:
            return
        time.sleep(1)


def boot(tree, db, base, sweeps_before=0):
    lapse(db)
    t0 = time.time()
    p = serve(tree, prod_env())
    try:
        r = {"boot_s": round(time.time() - t0, 1), "stamp": wait_stamp(db)}
        h = login(base)
        r["sweep"] = wait_sweep(db, sweeps_before)
        sc = httpx.get(f"{base}/api/admin/scope", headers=h, timeout=60).json()
        modes = sc.get("modes") or {}
        r["enforced"] = sum(m == "enforce" for m in modes.values())
        r["observe"] = sorted(c for c, m in modes.items() if m != "enforce")
        snap(base, h)
        time.sleep(20)
        r["snap"], r["snap_b"] = snap(base, h), snap(base, h)
        hb = {"X-Rate-Limit-Bypass": BYPASS}
        r["signup_meta"] = httpx.get(f"{base}/api/signup/meta", headers=hb).json()
        r["signup_unreachable"] = {
            "code": httpx.get(f"{base}/api/signup/code?code=TS1234", headers=hb).status_code,
            "start": httpx.post(f"{base}/api/signup/start", headers=hb, json={"company_name": "x", "email": "a@kkt-test.invalid"}).status_code,
            "verify": httpx.post(f"{base}/api/signup/verify", headers=hb, json={"token": "x", "code": "123456"}).status_code,
        }  # fmt: skip
        me = httpx.get(f"{base}/api/auth/me", headers=h, timeout=30).json()
        r["kkt_me_wording_field"] = "wording" in me
        r["site_reports"] = {p: (lambda x: [x.status_code, x.json() if x.status_code == 200 else None])(
            httpx.get(f"{base}/api/site-reports/{p}", headers=h, timeout=30)) for p in ("me", "settings")}  # fmt: skip
        r["demo_may_start"] = subprocess.run([sys.executable, "-c", "from routers import demo_refresh as d; print(d.may_start())"],
                                             cwd=tree, env=prod_env(), capture_output=True, text=True).stdout.strip()  # fmt: skip
    finally:
        stop(p)
    return r


def uniq(c, field):
    return sorted(n for n, i in c.index_information().items() if i.get("unique") and field in dict(i["key"]))


def hash_list(xs):
    import hashlib

    return hashlib.sha256("\n".join(xs).encode()).hexdigest()[:16]


def expected(db, exp: dict, perm: dict, roles_before: dict) -> dict:
    """OA2: each expected write is justified only by its own check: new permission codes (plus route_refs-only
    additions), roles that only GAINED the listed codes (by role name; nothing removed), a collection's document count."""
    out = {}
    if "permissions" in exp:
        new = set(exp["permissions"]["new_codes"])
        bad = {c: v for c, v in perm.items() if not (c in new or (v["fields"] == ["route_refs"] and not v["removed"]))}
        out["permissions"] = {"new_codes": sorted(new & set(perm)), "unexpected": bad, "ok": not bad}
    if "roles" in exp:
        got, bad = {}, {}
        for r in db.roles.find({}, {"_id": 0}):
            o = roles_before.get(r["id"]) or {}
            if o == r:
                continue
            add, rem = (
                sorted(set(r.get("permissions") or []) - set(o.get("permissions") or [])),
                sorted(set(o.get("permissions") or []) - set(r.get("permissions") or [])),
            )
            fields = sorted(k for k in set(o) | set(r) if o.get(k) != r.get(k))
            got[r.get("name")] = {"added": add, "removed": rem, "fields": fields}
            if (
                rem
                or set(add) - set(exp["roles"].get(r.get("name"), []))
                or set(fields) - {"permissions", "defaults_applied", "updated_at"}
            ):
                bad[r.get("name")] = got[r.get("name")]
        out["roles"] = {"changed": got, "unexpected": bad, "ok": bool(got) and not bad}
    for coll, want in exp.items():
        if coll not in ("permissions", "roles"):
            n = db[coll].count_documents({})
            out[coll] = {
                "docs": n,
                "indexes": sorted(i["name"] for i in db[coll].list_indexes()),
                "ok": n == want["docs"],
            }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--base-tree", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument(
        "--expect", help="OA2: JSON of this pocket's expected writes beyond a plain restart (see expected())"
    )
    a = ap.parse_args()
    cli = MongoClient(os.environ["MONGO_URL"])
    restore(a.src, DST)
    db = cli[DST]
    base = f"http://127.0.0.1:{8073}"
    rep = {"src": a.src, "demo_marker_removed": db.demo_marker.delete_many({}).deleted_count}
    r5tree = os.path.join(a.base_tree, "backend")
    live = boot(r5tree, db, base)  # 1. live today: Release 5 stamped, enforced, sweeping
    rep["release5_live"] = {k: v for k, v in live.items() if not k.startswith("snap")}
    h0, q0 = hashes(db), checksum(DST)
    ctl = boot(r5tree, db, base, (live["sweep"].get("runs") or 0))  # 2. control: a plain Release-5 restart
    h1 = hashes(db)
    rep["release5_restart_writes"] = changed(h0, h1)
    perms_before = {d["code"]: d for d in db.permissions.find({}, {"_id": 0})}
    roles_before = {d["id"]: d for d in db.roles.find({}, {"_id": 0})}
    home = (db.platform_settings.find_one({"key": "home_company_id"}) or {}).get("value")

    def counters():
        out = {}
        for coll, field, scope in (("bookings", "booking_number", "booking_number"), ("demands", "demand_number", "demand_number"),
                                   ("waivers", "cn_number", "credit_note_number"), ("site_visits", "visit_number", "visit_number")):  # fmt: skip
            got = [
                x[field] for x in db[coll].find({"company_id": home, field: {"$type": "string"}}, {"_id": 0, field: 1})
            ]
            out[scope] = {"max": max(got, default=None), "count": len(got), "hash": hash_list(sorted(got)),
                          "counters": sorted((c.get("key"), c.get("seq")) for c in db.counters.find({"company_id": home, "scope": scope})),
                          "unique_index": uniq(db[coll], field)}  # fmt: skip
        return out

    bk0 = counters()
    r6 = boot(BACKEND, db, base, (ctl["sweep"].get("runs") or 0))  # 3. this build
    h2 = hashes(db)
    rep["release6"] = {k: v for k, v in r6.items() if not k.startswith("snap")}
    rep["release6_writes"] = changed(h1, h2)
    rep["release6_extra_writes"] = sorted(set(rep["release6_writes"]) - set(rep["release5_restart_writes"]))
    rep["release6_extra_detail"] = {c: [h1.get(c), h2.get(c)] for c in rep["release6_extra_writes"]}
    # intended: the permission registry syncs route_refs for the new routes (added refs only, nothing else moves)
    perm = {}
    for d in db.permissions.find({}, {"_id": 0}):
        o = perms_before.get(d["code"]) or {}
        f = sorted(k for k in set(o) | set(d) if o.get(k) != d.get(k))
        if f:
            perm[d["code"]] = {"fields": f, "added": sorted(set(d.get("route_refs") or []) - set(o.get("route_refs") or [])),
                               "removed": sorted(set(o.get("route_refs") or []) - set(d.get("route_refs") or []))}  # fmt: skip
    rep["permissions_changed"] = perm
    intended_perm = all(v["fields"] == ["route_refs"] and not v["removed"] for v in perm.values())
    exp = json.load(open(a.expect)) if a.expect else {}
    rep["expected_writes"] = expected(db, exp, perm, roles_before) if exp else {}
    rep["release6_unintended_writes"] = [
        c
        for c in rep["release6_extra_writes"]
        if not (c == "permissions" and intended_perm) and not rep["expected_writes"].get(c, {}).get("ok")
    ]
    moves = set(diff(ctl["snap"], ctl["snap_b"])) | set(diff(live["snap"], ctl["snap"]))
    d = {
        k: [x for x in v if "last_login_at" not in x]
        for k, v in diff(ctl["snap"], r6["snap"]).items()
        if k not in moves
    }
    rep["kkt_diff_vs_release5"] = {k: v for k, v in d.items() if v and [x for x in v if not tied(db, x)]}
    rep["kkt_surfaces"] = len(r6["snap"])
    rep["kkt_non_200"] = {k: v[0] for k, v in r6["snap"].items() if v[0] != 200}
    rep["clock_moved_surfaces"] = sorted(moves)
    rep["q96_identical"] = q0 == checksum(DST)
    rep["booking_numbers"] = {"before": bk0, "after": counters()}
    rep["companies"] = db.companies.count_documents({})
    rep["company_less_after"] = missing(db)
    rs = rep["release6"]
    ok_signup = rs["signup_meta"].get("enabled") is False and all(v == 404 for v in rs["signup_unreachable"].values())
    rep["PASS"] = bool(rs["stamp"].get("state") == "done" and rs["stamp"] == rep["release5_live"]["stamp"]
                       and not rep["company_less_after"] and not rs["observe"] and rs["sweep"].get("state") == "ok"
                       and not rep["kkt_diff_vs_release5"] and not rep["kkt_non_200"] and not rs["kkt_me_wording_field"]
                       and ok_signup and rep["companies"] == 1 and rep["q96_identical"]
                       and not rep["release6_unintended_writes"]
                       and rs["site_reports"]["settings"][1]["status"] == "not_connected" and rs["demo_may_start"] not in ("", "None")
                       and rep["booking_numbers"]["before"] == rep["booking_numbers"]["after"])  # fmt: skip
    json.dump(rep, open(a.out, "w"), indent=1, default=str)
    print(json.dumps(rep, default=str)[:5000])
    if rep["PASS"]:
        cli.drop_database(DST)


if __name__ == "__main__":
    main()
