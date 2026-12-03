"""MC1d lab-only isolation smoke (REQ-1016, JRN-552, Q-196) in a SCRATCH copy — never on the preview.
A second company with its own small data set signs in and calls every GET route: 0 KKT records anywhere, KKT ids give
not found, its own data shows. python tools/lab/mc1_isolation_smoke.py --src test_database --out F"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
import uuid
from datetime import UTC, datetime

import httpx
from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
from mc1_stamp_lab import PORT, env_for, restore, stamp_proc  # noqa: E402

UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
EMAIL, PW = "owner@lab2-builders.in", "Lab2@Smoke-12345"
SKIP = ("/api/admin/backup", "/api/load-test", "/api/admin/reseed", "/api/demo", "/api/ops/offsite")


def second_company(db) -> dict:
    from core.passwords import hash_password

    now = datetime.now(UTC).isoformat()
    kkt = db.companies.find_one({})
    cid = str(uuid.uuid4())
    db.companies.insert_one({**{k: v for k, v in kkt.items() if k not in ("_id", "company_code", "short_code")},
                             "id": cid, "company_id": cid, "name": "Lab Two Builders", "brand": "Lab Two",
                             "created_at": now, "company_code": None})  # fmt: skip
    role = db.roles.find_one({"company_id": kkt["id"], "name": "Super Admin"})
    rid = str(uuid.uuid4())
    db.roles.insert_one({**{k: v for k, v in role.items() if k != "_id"}, "id": rid, "company_id": cid})
    admin = db.users.find_one({"email": "admin@kkt.in"})
    uid = str(uuid.uuid4())
    db.users.insert_one({**{k: v for k, v in admin.items() if k not in ("_id", "mfa_secret", "pin_phone", "pin_hash")},
                         "id": uid, "company_id": cid, "email": EMAIL, "name": "Lab Two Owner", "role_id": rid,
                         "password_hash": hash_password(PW), "password_history": [], "mfa_enabled": False,
                         "session_epoch": 0, "is_demo": False})  # fmt: skip
    pid, bid, cust, lead = (str(uuid.uuid4()) for _ in range(4))
    base = {"company_id": cid, "created_at": now, "updated_at": now, "is_active": True}
    db.projects.insert_one({**base, "id": pid, "name": "Lab Two Residency", "code": "L2R", "status": "Planning"})
    db.blocks.insert_one({**base, "id": bid, "project_id": pid, "name": "Tower L", "code": "TL", "block_type_id": None})
    db.customers.insert_one(
        {**base, "id": cust, "full_name": "Lab Two Buyer", "phone": "9000000002", "customer_code": "CUST-2627-0001"}
    )
    db.leads.insert_one(
        {
            **base,
            "id": lead,
            "name": "Lab Two Lead",
            "phone": "9000000003",
            "status": "New",
            "lead_number": "LD-2627-0001",
        }
    )
    return {"company_id": cid, "own_ids": {pid, bid, cust, lead, uid, rid}}


def kkt_ids(db, kkt: str) -> set[str]:
    ids = set()
    for c in ("projects", "blocks", "flats", "bookings", "customers", "leads", "payments", "demands", "users", "roles",
              "site_visits", "files", "documents", "refunds", "waivers", "service_requests", "notices"):  # fmt: skip
        ids.update(d["id"] for d in db[c].find({"company_id": kkt}, {"_id": 0, "id": 1}) if d.get("id"))
    return ids | {kkt}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="test_database")
    ap.add_argument("--dst", default="kkt_mc1_iso")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert a.dst not in ("test_database", os.environ.get("DB_NAME")), "scratch copies only"
    from tools._env import bind_db

    bind_db(a.dst)
    cli = MongoClient(os.environ["MONGO_URL"])
    restore(a.src, a.dst)
    db = cli[a.dst]
    stamp = stamp_proc(a.dst, None)
    kkt = db.companies.find_one({}, sort=[("created_at", 1)])["id"]
    two = second_company(db)
    kids = kkt_ids(db, kkt)
    sample = {c: (db[c].find_one({"company_id": kkt}, {"_id": 0, "id": 1}) or {}).get("id")
              for c in ("projects", "blocks", "flats", "bookings", "customers", "leads", "payments", "users")}  # fmt: skip
    env = env_for(a.dst)
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(PORT)],
                         cwd=BACKEND, env=env, stdout=open("/tmp/mc1iso.log", "w"), stderr=subprocess.STDOUT,
                         start_new_session=True)  # fmt: skip
    rep = {"stamp": {k: stamp.get(k) for k in ("state", "stamped", "failed", "enforced_now")}, "routes": 0, "leaks": [],
           "kkt_id_open": [], "own_seen": False, "status": {}}  # fmt: skip
    try:
        base = f"http://127.0.0.1:{PORT}"
        for _ in range(300):
            try:
                if httpx.get(f"{base}/api/health", timeout=2).json().get("startup", {}).get("done"):
                    break
            except Exception:  # noqa: BLE001
                pass
            time.sleep(1)
        bypass = {"X-Rate-Limit-Bypass": env["LOGIN_RATE_LIMIT_BYPASS_TOKEN"]}
        r = httpx.post(f"{base}/api/auth/login", json={"email": EMAIL, "password": PW}, headers=bypass, timeout=30)
        assert r.status_code == 200, r.text[:300]
        h = {"Authorization": f"Bearer {r.json()['access_token']}", **bypass}
        rep["scope_switch_status"] = httpx.get(f"{base}/api/admin/scope", headers=h, timeout=30).status_code  # 403
        paths = httpx.get(f"{base}/api/openapi.json", timeout=30).json()["paths"]
        param = re.compile(r"\{([^}]+)\}")
        with httpx.Client(base_url=base, headers=h, timeout=120) as c:
            for path, ops in sorted(paths.items()):
                if "get" not in ops or path.startswith(SKIP) or "/portal/" in path or "/public/" in path:
                    continue
                names = param.findall(path)
                url = path
                for n in names:  # every id-taking route gets a KKT id: must be "not found" (or forbidden), never data
                    coll = next((c for c in sample if n.startswith(c[:-1].replace("_", ""))), "bookings")
                    url = url.replace("{" + n + "}", sample.get(coll) or sample["bookings"])
                rep["routes"] += 1
                try:
                    resp = c.get(url)
                except Exception as e:  # noqa: BLE001
                    rep["status"][path] = f"error {type(e).__name__}"
                    continue
                rep["status"].setdefault(str(resp.status_code), 0)
                rep["status"][str(resp.status_code)] += 1
                found = (set(UUID.findall(resp.text)) & kids) - set(UUID.findall(url))  # an id echoed back is no data
                if resp.status_code >= 500:
                    rep.setdefault("errors_5xx", []).append({"url": url, "body": resp.text[:200]})
                if found and resp.status_code < 400:
                    rep["leaks"].append(
                        {"path": path, "url": url, "status": resp.status_code, "kkt_ids": sorted(found)[:5]}
                    )
                if names and resp.status_code == 200 and found:
                    rep["kkt_id_open"].append(url)
                if path == "/api/projects" and two["own_ids"] & set(UUID.findall(resp.text)):
                    rep["own_seen"] = True
    finally:
        os.killpg(p.pid, 15)
        p.wait(30)
    rep["q196_kkt_records_visible"] = len(rep["leaks"])
    json.dump(rep, open(a.out, "w"), indent=1, default=str)
    print(json.dumps({k: rep.get(k) for k in ("routes", "q196_kkt_records_visible", "own_seen", "status", "errors_5xx")},
                     default=str))  # fmt: skip
    for x in rep["leaks"][:30]:
        print("LEAK", x)
    cli.drop_database(a.dst)


if __name__ == "__main__":
    main()
