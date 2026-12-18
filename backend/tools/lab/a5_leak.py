"""A5 Q-159: P5 words in ENQ-1…5 for no-P5 users, and lead phones shown to a user the classic lead-register would not show."""

import os
import re
import sys

import requests

API = sys.argv[1].rstrip("/") + "/api"
P5 = re.compile(r"\bP5\b|\bcash\b|\bdeal\b|total deal", re.I)
PHONE = re.compile(r"\b[6-9]\d{9}\b")
leaks = 0
for email in ("tscheck.nop5@kkt.in", "accounts.ao@kkt.in", "tscheck.novisit@kkt.in", "admin@kkt.in"):
    h = {
        "Authorization": "Bearer "
        + requests.post(f"{API}/auth/login", json={"email": email, "password": os.environ["DEMO_PASSWORD"]}).json()[
            "access_token"
        ]
    }
    reg = requests.get(f"{API}/reports/v3/lead-register", params={"page_size": 500, "cols": "phone,lead_number",
                       "period_from": "2000-01-01"}, headers=h)  # fmt: skip
    allowed = {r.get("phone") for r in reg.json().get("rows", [])} if reg.status_code == 200 else set()
    for code in ("ENQ-1", "ENQ-2", "ENQ-3", "ENQ-4", "ENQ-5"):
        r = requests.post(f"{API}/powerful/enq/{code}", json={"filters": {}}, headers=h)
        if r.status_code != 200:
            print(email, code, r.status_code)
            continue
        s, ao = r.text, r.json()["account_only"]
        p5 = len(P5.findall(s)) if ao else 0
        phones = {p for p in PHONE.findall(s)} - {re.sub(r"\D", "", p or "")[-10:] for p in allowed}
        leaks += p5 + len(phones)
        print(
            email,
            code,
            "account_only" if ao else "P5 view",
            "P5 words",
            p5,
            "phones beyond the classic register",
            len(phones),
        )
print("Q-159 leaks:", leaks)
sys.exit(1 if leaks else 0)
