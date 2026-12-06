"""Simulated first publish (tools/sim_prod.sh on a COPY of test_database, billpe URL, trimmed files): lockdown → reset →
clean start. Prints facts only. Usage: python tools/sim_first_launch.py <port>"""

import os
import sys

import requests

A = f"http://127.0.0.1:{sys.argv[1]}/api"
B = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}
OWNER = {"email": os.environ["OWNER_BOOTSTRAP_EMAIL"], "password": os.environ["OWNER_BOOTSTRAP_PASSWORD"]}
bad = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (f" — {info}" if info else ""))
    bad.extend([] if ok else [name])


def login(body):
    return requests.post(A + "/auth/login", json=body, headers=B)


check("health 200", requests.get(A + "/health").status_code == 200)
r = login({"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
check(
    "demo admin refused (lockdown)", r.status_code == 403 and r.json().get("code") == "SETUP_IN_PROGRESS", r.text[:110]
)
r = login(OWNER)
check("owner logs in from the live secrets", r.ok, str(r.status_code))
H = {**B, "Authorization": "Bearer " + r.json()["access_token"]}
fl = requests.get(A + "/admin/ops", headers=H).json()["first_launch"]
check("System Health red", fl["copied"] and fl["tone"] == "red", fl["message"])
check("extra databases listed", isinstance(fl["extra_databases"], list), str(fl["extra_databases"])[:160])
st = requests.get(A + "/admin/first-launch", headers=H).json()
check("action available", st["available"] is True)
r = requests.post(A + "/admin/first-launch-reset", headers=H, json={"phrase": "RESET TO CLEAN"})
check("typo refused", r.status_code == 400 and r.json().get("code") == "PHRASE_MISMATCH")
r = requests.post(A + "/admin/first-launch-reset", headers=H, json={"phrase": "RESET TO CLEAN START"}, timeout=280)
check("reset ran", r.ok, r.text[:160])
r = login(OWNER)
check("owner logs in after the reset", r.ok, str(r.status_code))
H = {**B, "Authorization": "Bearer " + r.json()["access_token"]}
check("demo admin gone", login({"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).status_code == 401)
st = requests.get(A + "/admin/first-launch", headers=H).json()
check("action gone", st["available"] is False and st["tone"] == "ok", st["message"])
n = {p: requests.get(A + p, headers=H, params={"page_size": 5}).json().get("total") for p in ("/projects", "/bookings", "/customers")}  # fmt: skip
check("clean data", all(v == 0 for v in n.values()), str(n))
r = requests.post(A + "/admin/first-launch-reset", headers=H, json={"phrase": "RESET TO CLEAN START"})
check("reset refused afterwards", r.status_code == 409, str(r.status_code))
print(f"{len(bad)} failed")
sys.exit(1 if bad else 0)
