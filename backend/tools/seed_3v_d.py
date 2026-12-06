"""3V-D tester seed (preview only, reversible). A Sales user limited to Shree Ganesh Heights (SGH) and one PDF
document on Ganesh Green Villas (GGV), so "another project's user is refused" (REQ-733/JRN-398) can be tried.
`--undo` deactivates the user and removes the document. Usage: python tools/seed_3v_d.py [BASE] [--undo]"""

import json
import os
import sys

import requests
from pymongo import MongoClient

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://localhost:8001")
UNDO = "--undo" in sys.argv
STATE = "/app/memory/qa/phase3v/d_seed_state.json"
EMAIL = "sales.sgh@kkt.in"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
assert os.environ["DB_NAME"] == "test_database", "preview only"


def session():
    s = requests.Session()
    s.headers["X-Rate-Limit-Bypass"] = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")
    t = s.post(f"{BASE}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
    s.headers["Authorization"] = f"Bearer {t.json()['access_token']}"
    return s


def seed():
    s = session()
    sgh = db.projects.find_one({"code": "SGH"}, {"_id": 0, "id": 1})
    ggv = db.projects.find_one({"code": "GGV"}, {"_id": 0, "id": 1})
    role = db.roles.find_one({"name": "Sales"}, {"_id": 0, "id": 1})
    u = db.users.find_one({"email": EMAIL}, {"_id": 0, "id": 1})
    if u:
        s.patch(f"{BASE}/api/users/{u['id']}", json={"is_active": True}).raise_for_status()
        uid = u["id"]
    else:
        r = s.post(
            f"{BASE}/api/users",
            json={
                "name": "Sales SGH only (3V-D)",
                "email": EMAIL,
                "password": os.environ["DEMO_PASSWORD"],
                "role_id": role["id"],
                "project_scope": [sgh["id"]],
            },
        )
        assert r.status_code in (200, 201), r.text
        uid = r.json()["id"]
    pdf = b"%PDF-1.4\n% 3V-D GGV-only document\n%%EOF\n"
    r = s.post(
        f"{BASE}/api/documents",
        files={"file": ("ggv-only-3vd.pdf", pdf, "application/pdf")},
        data={"entity_type": "project", "entity_id": ggv["id"]},
    )
    assert r.status_code == 201, r.text
    out = {"user_id": uid, "email": EMAIL, "ggv_project_id": ggv["id"], "ggv_document_id": r.json()["id"]}
    json.dump(out, open(STATE, "w"), indent=1)
    print(json.dumps(out, indent=1))


def undo():
    st = json.load(open(STATE))
    s = session()
    s.delete(f"{BASE}/api/documents/{st['ggv_document_id']}")
    s.patch(f"{BASE}/api/users/{st['user_id']}", json={"is_active": False})
    print("undone", st)


if __name__ == "__main__":
    undo() if UNDO else seed()
