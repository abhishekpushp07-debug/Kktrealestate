"""A5 tscheck-a5 Inquiries fixture (preview only, idempotent, purgeable with --purge). Through the audited API:
- "tscheck-a5 Late": follow-up promised yesterday, logged today → late;
- "tscheck-a5 On time": follow-up promised tomorrow, logged today → on time;
- "tscheck-a5 Visited": a visit Completed, then the lead moved to Converted;
- "tscheck-a5 No-show": a visit marked No-show;
- "tscheck-a5 Lost": moved to Lost with a reason."""

import os
import sys
import uuid
from datetime import datetime, timedelta

import requests
from pymongo import MongoClient

BASE = os.environ.get("SEED_BASE", "http://localhost:8001")
API = f"{BASE}/api"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
tok = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
NAMES = ["tscheck-a5 Late", "tscheck-a5 On time", "tscheck-a5 Visited", "tscheck-a5 No-show", "tscheck-a5 Lost"]


def call(method, path, body=None, ok=(200, 201, 204)):
    r = requests.request(method, f"{API}{path}", json=body, headers={**H, "Idempotency-Key": str(uuid.uuid4())})
    assert r.status_code in ok, (path, r.status_code, r.text[:300])
    return r.json() if r.content else {}


def lead(name, i):
    got = db.leads.find_one({"name": name, "deleted_at": None}, {"_id": 0, "id": 1})
    if got:
        return got["id"], False
    proj = db.projects.find_one({"name": "Shree Ganesh Heights"}, {"_id": 0, "id": 1})
    body = {"name": name, "phone": f"98{uuid.uuid4().int % 10**8:08d}", "project_id": proj["id"], "source": "Website",
            "budget_max": 5000000 + i * 100000}  # fmt: skip
    return call("POST", "/leads", body)["id"], True


def stage(lid, status, **kw):
    call("POST", f"/leads/{lid}/stage", {"status": status, **kw})


def visit(lid, action, **kw):
    proj = db.projects.find_one({"name": "Shree Ganesh Heights"}, {"_id": 0, "id": 1})
    v = db.site_visits.find_one({"lead_id": lid}, {"_id": 0, "id": 1, "status": 1})
    for d in range(0, 14) if not v else []:  # the first free slot from today
        for slot in ("10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"):
            day = (datetime.now().date() + timedelta(days=d)).isoformat()
            r = requests.post(f"{API}/site-visits", json={"project_id": proj["id"], "date": day, "slot_start": slot,
                              "lead_id": lid}, headers={**H, "Idempotency-Key": str(uuid.uuid4())})  # fmt: skip
            if r.status_code == 201:
                v = r.json()
                break
        if v:
            break
    if v.get("status") not in ("Completed", "No-show"):
        call("POST", f"/site-visits/{v['id']}/{action}", kw)
    return v["id"]


def purge():
    ids = [x["id"] for x in db.leads.find({"name": {"$in": NAMES}}, {"_id": 0, "id": 1})]
    print(
        "customers",
        db.customers.delete_many({"lead_id": {"$in": ids}, "full_name": {"$regex": "^tscheck-a5"}}).deleted_count,
    )
    print("visits", db.site_visits.delete_many({"lead_id": {"$in": ids}}).deleted_count,
          "leads", db.leads.delete_many({"id": {"$in": ids}}).deleted_count)  # fmt: skip


if "--purge" in sys.argv:
    purge()
    sys.exit()
now = datetime.now().astimezone()
late, new = lead(NAMES[0], 0)
if new:
    stage(late, "Contacted", note="tscheck-a5")
    call(
        "POST",
        f"/leads/{late}/follow-ups",
        {"note": "Call back", "next_follow_up_at": (now - timedelta(days=1)).isoformat()},
    )
    call(
        "POST",
        f"/leads/{late}/follow-ups",
        {"note": "Called a day late", "next_follow_up_at": (now + timedelta(days=3)).isoformat()},
    )
ontime, new = lead(NAMES[1], 1)
if new:
    stage(ontime, "Contacted", note="tscheck-a5")
    call(
        "POST",
        f"/leads/{ontime}/follow-ups",
        {"note": "Call back", "next_follow_up_at": (now + timedelta(days=1)).isoformat()},
    )
    call(
        "POST",
        f"/leads/{ontime}/follow-ups",
        {"note": "Called early", "next_follow_up_at": (now + timedelta(days=4)).isoformat()},
    )
vis, _ = lead(NAMES[2], 2)
visit(vis, "complete", outcome="Interested")
if db.leads.find_one({"id": vis})["status"] != "Converted":
    call("POST", f"/leads/{vis}/convert", {})  # makes the customer "tscheck-a5 Visited" (purged with the fixture)
nos, _ = lead(NAMES[3], 3)
visit(nos, "no-show")
lost, new = lead(NAMES[4], 4)
if new:
    stage(lost, "Lost", lost_reason="Budget mismatch", note="tscheck-a5")
for n in NAMES:
    x = db.leads.find_one({"name": n}, {"_id": 0, "lead_number": 1, "status": 1, "follow_ups.at": 1,
                                         "follow_ups.next_follow_up_at": 1, "lost_reason": 1})  # fmt: skip
    print(n, x)
