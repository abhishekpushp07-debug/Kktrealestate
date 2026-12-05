"""MC2 Q-197 cross-company scan on the PREVIEW: KKT + two tscheck companies, each signed in, call every GET route
(lists, details with the other companies' ids, exports, search, files, notifications, history). Pass = no response of
one company carries any id of another company. Seeds the tscheck companies (sign-up through the test sink, then a
project / customer / lead each through the API) if they do not exist yet.
python tools/lab/mc2_cross_scan.py --out /app/memory/qa/phaseMC2/q197_cross_scan.json"""

import argparse
import json
import os
import re
import sys
import time

import httpx
from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BACKEND)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(BACKEND, ".env"))
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
SKIP = (
    "/api/admin/backup",
    "/api/admin/load-test",
    "/api/admin/reseed",
    "/api/admin/demo-refresh",
    "/api/load-test",
    "/api/demo",
    "/api/ops/offsite",
    "/api/portal/",
    "/api/public/",
    "/api/signup",
    "/api/auth/login-options",
)  # fmt: skip  (login-options: the public, pre-sign-in page of this deployment)
TS = [  # the two preview tscheck companies (test sink emails; documented in memory/test_credentials.md)
    {"company_name": "tscheck Alpha Builders", "state": "Bihar", "full_name": "Alpha Owner", "phone": "9876501001",
     "email": "owner.alpha@kkt-test.invalid", "pin": "582913", "digits": "4821"},
    {"company_name": "tscheck Beta Homes", "state": "Jharkhand", "full_name": "Beta Owner", "phone": "9876502002",
     "email": "owner.beta@kkt-test.invalid", "pin": "639174", "digits": "5932"},
]  # fmt: skip
SAFE_IDS = {"00000000-0000-0000-0000-000000000000"}


def sink_code(db, email):
    for _ in range(20):
        r = db.test_email_sink.find_one({"to": email, "kind": "signup_code"}, sort=[("at", -1)])
        if r:
            return re.search(r"<b>(\d{6})</b>", r["html"]).group(1)
        time.sleep(0.5)
    raise RuntimeError("no code in the sink")


def ensure_company(c, db, base):
    from services.staff_auth import code_prefix

    code = f"{code_prefix(c['company_name'])}{c['digits']}"
    if not db.companies.find_one({"company_code": code}):
        body = {**c, "pin_confirm": c["pin"]}
        r = httpx.post(f"{base}/api/signup/start", json=body, timeout=30)
        r.raise_for_status()
        v = httpx.post(f"{base}/api/signup/verify", timeout=60,
                       json={"request_id": r.json()["request_id"], "code": sink_code(db, c["email"])})  # fmt: skip
        v.raise_for_status()
    r = httpx.post(
        f"{base}/api/auth/staff/login", json={"code": code, "phone": c["phone"], "pin": c["pin"]}, timeout=30
    )
    r.raise_for_status()
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    cid = db.companies.find_one({"company_code": code})["id"]
    tag = code[-4:]
    if not db.projects.find_one({"company_id": cid}):
        httpx.post(
            f"{base}/api/projects", headers=h, timeout=30, json={"name": f"tscheck {tag} Project", "code": f"T{tag}"}
        )
        httpx.post(f"{base}/api/customers", headers=h, timeout=30,
                   json={"full_name": f"tscheck {tag} Customer", "phone": f"98765{tag}9"[:10]})  # fmt: skip
        httpx.post(
            f"{base}/api/leads",
            headers=h,
            timeout=30,
            json={"name": f"tscheck {tag} Lead", "phone": f"97765{tag}8"[:10]},
        )
    return {"label": code, "company_id": cid, "headers": h}


def ids_of(db, cid):
    out = {cid}
    for name in db.list_collection_names():
        if name.startswith("system.") or name in ("companies",):
            continue
        for d in db[name].find({"company_id": cid, "id": {"$exists": True}}, {"_id": 0, "id": 1}):
            if isinstance(d.get("id"), str):
                out.add(d["id"])
    return out - SAFE_IDS


def sample_ids(db, cid):
    return {c: (db[c].find_one({"company_id": cid}, {"_id": 0, "id": 1}) or {}).get("id")
            for c in ("projects", "blocks", "flats", "bookings", "customers", "leads", "payments", "users", "files",
                      "roles", "notifications", "documents")}  # fmt: skip


def markers_of(db, cid):
    """Names / emails a response could carry without any id (REQ-1027: no KKT names, numbers, letterhead, settings)."""
    m = {(db.companies.find_one({"id": cid}) or {}).get("name") or ""}
    m |= {c["full_name"] for c in db.customers.find({"company_id": cid}, {"_id": 0, "full_name": 1}).limit(40)}
    m |= {u["email"] for u in db.users.find({"company_id": cid}, {"_id": 0, "email": 1}).limit(40)
          if "@phone-login.local" not in (u.get("email") or "")}  # fmt: skip
    m |= {b["booking_number"] for b in db.bookings.find({"company_id": cid}, {"_id": 0, "booking_number": 1}).limit(40)}
    return {x for x in m if x and len(x) >= 6}


def scan(base, me, others, other_ids, samples, rep, marks=frozenset()):
    paths = httpx.get(f"{base}/api/openapi.json", timeout=30).json()["paths"]
    param = re.compile(r"\{([^}]+)\}")
    res = {"routes": 0, "status": {}, "leaks": [], "errors_5xx": []}
    with httpx.Client(base_url=base, headers=me["headers"], timeout=180) as c:
        for path, ops in sorted(paths.items()):
            if "get" not in ops or path.startswith(SKIP):
                continue
            names = param.findall(path)
            urls = [path]
            for o in others:  # every id-taking route gets each other company's ids: never data
                u = path
                for n in names:
                    coll = next((k for k in samples[o] if n.startswith(k[:-1].replace("_", ""))), "projects")
                    u = u.replace("{" + n + "}", samples[o].get(coll) or samples[o]["projects"] or "x")
                urls.append(u) if names else None
            for url in urls[1:] if names else urls:
                res["routes"] += 1
                try:
                    resp = c.get(url)
                except Exception as e:  # noqa: BLE001
                    res["status"][f"error {type(e).__name__}"] = res["status"].get(f"error {type(e).__name__}", 0) + 1
                    continue
                res["status"][str(resp.status_code)] = res["status"].get(str(resp.status_code), 0) + 1
                if resp.status_code >= 500:
                    res["errors_5xx"].append({"url": url, "body": resp.text[:200]})
                found = (set(UUID.findall(resp.text)) & other_ids) - set(UUID.findall(url))
                words = {w for w in marks if w in resp.text}
                if (found or words) and resp.status_code < 400:
                    res["leaks"].append({"url": url, "status": resp.status_code, "ids": sorted(found)[:5],
                                         "words": sorted(words)[:5]})  # fmt: skip
    rep[me["label"]] = res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    base = a.base
    pw = os.environ["TEST_PASSWORD"]
    r = httpx.post(f"{base}/api/auth/login", json={"email": "admin@kkt.in", "password": pw}, timeout=30)
    r.raise_for_status()
    home = db.platform_settings.find_one({"key": "home_company_id"})["value"]
    cos = [{"label": "KKT", "company_id": home, "headers": {"Authorization": f"Bearer {r.json()['access_token']}"}}]
    cos += [ensure_company(c, db, base) for c in TS]
    ids = {c["label"]: ids_of(db, c["company_id"]) for c in cos}
    samples = {c["label"]: sample_ids(db, c["company_id"]) for c in cos}
    marks = {c["label"]: markers_of(db, c["company_id"]) for c in cos}
    rep = {"companies": {c["label"]: len(ids[c["label"]]) for c in cos}}
    for me in cos:
        others = [c["label"] for c in cos if c["label"] != me["label"]]
        scan(base, me, others, set().union(*(ids[o] for o in others)), samples, rep,
             set().union(*(marks[o] for o in others)))  # fmt: skip
    rep["q197_leaks"] = sum(len(rep[c["label"]]["leaks"]) for c in cos)
    json.dump(rep, open(a.out, "w"), indent=1, default=str)
    print(json.dumps({k: (v if not isinstance(v, dict) or "routes" not in v else
                          {x: v[x] for x in ("routes", "status")} | {"leaks": len(v["leaks"]), "5xx": len(v["errors_5xx"])})
                      for k, v in rep.items()}, default=str))  # fmt: skip


if __name__ == "__main__":
    main()
