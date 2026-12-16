"""Clean-shell publish proof (root's plan C): start a trimmed production-like copy on an EMPTY scratch DB (exactly what
production gets when the preview DB is the empty shell), with a live-like owner, and probe it. Prints PASS/FAIL lines and
the collection counts. Usage: python tools/clean_shell_probe.py <port> <db>  (OWNER_BOOTSTRAP_* from the environment)"""

import os
import sys
import time

import requests
from pymongo import MongoClient

PORT, DBN = sys.argv[1], sys.argv[2]
A = f"http://127.0.0.1:{PORT}/api"
B = {"x-forwarded-host": "www.billpe.com", "host": "www.billpe.com"}
fails = 0


def check(name, ok, info=""):
    global fails
    fails += 0 if ok else 1
    print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info and not ok else ""), flush=True)


for _ in range(120):
    try:
        if requests.get(A + "/health", timeout=3).status_code == 200:
            break
    except requests.RequestException:
        time.sleep(1)
        continue
    time.sleep(1)
check("health 200", requests.get(A + "/health", timeout=5).status_code == 200)
tok = None
for _ in range(60):  # the owner appears once start-up (shell seed + owner bootstrap) has run
    r = requests.post(A + "/auth/login", json={"email": os.environ["OWNER_BOOTSTRAP_EMAIL"],
                                               "password": os.environ["OWNER_BOOTSTRAP_PASSWORD"]}, headers=B)  # fmt: skip
    if r.status_code == 200:
        tok = r.json()["access_token"]
        break
    time.sleep(2)
check("owner logs in with the live-like secrets", bool(tok), r.status_code)
H = {**B, "Authorization": f"Bearer {tok}"}
demo = requests.post(
    A + "/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}, headers=B
)
check("demo admin refused", demo.status_code in (401, 403), demo.status_code)
fl = requests.get(A + "/admin/first-launch", headers=H).json()
check("no lockdown / no first-launch action (no marker)", not fl.get("available") and not fl.get("copied"), fl)
errs = []
for path in ("/dashboard/home", "/home-layout", "/projects", "/customers", "/bookings", "/master/payment-plans",
             "/master/flat-types", "/roles", "/admin/integrity-report", "/bookings/agreement-desk/list",
             "/universal/meta"):  # fmt: skip
    s = requests.get(A + path, headers=H, timeout=60).status_code
    if s >= 500 or s in (401, 403):
        errs.append((path, s))
check("Home, Masters, Reports, System Health endpoints load (no 5xx / denied)", not errs, errs)
ir = requests.get(A + "/admin/integrity-report", headers=H, timeout=60).json()
print("     integrity-report:", {k: ir.get(k) for k in ("status", "ok", "failed", "summary") if k in ir})
bk = requests.post(A + "/universal/books", json={"preset": "company", "format": "pdf", "filters": {}}, headers=H)
pdf_ok = False
if bk.status_code in (200, 202):
    bid = bk.json()["id"]
    for _ in range(60):
        j = requests.get(f"{A}/universal/books/{bid}", headers=H).json()
        if j["status"] == "done":
            f = requests.get(f"{A}/universal/books/{bid}/file", headers=H, timeout=60)
            pdf_ok = f.status_code == 200 and f.content[:4] == b"%PDF"
            print("     book bytes:", len(f.content))
            break
        time.sleep(1)
check("a Universal book on empty data prints (PDF)", pdf_ok, bk.status_code)
db = MongoClient(os.environ["MONGO_URL"])[DBN]
counts = {n: db[n].count_documents({}) for n in sorted(db.list_collection_names())}
biz = ("projects", "blocks", "flats", "customers", "bookings", "demands", "payments", "payment_plans", "bank_accounts")
check("no business data", all(counts.get(n, 0) == 0 for n in biz), {n: counts.get(n) for n in biz if counts.get(n)})
check("one user (the owner), no demo marker", counts.get("users") == 1 and not counts.get("demo_marker"),
      (counts.get("users"), counts.get("demo_marker")))  # fmt: skip
print("COUNTS", counts)
print(f"{fails} failed")
