"""Simulated-production probe (tools/sim_prod.sh servers). Prints facts only — never a credential value.
Usage: python tools/sim_prod_probe.py <empty_port> <data_port> <expect_fonts_ok 0|1>"""

import io
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.pdf_glyphs import drawable  # noqa: E402

EMPTY, DATA, WANT_OK = sys.argv[1], sys.argv[2], sys.argv[3] == "1"
B = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}
bad = []


def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (f" — {info}" if info else ""))
    if not ok:
        bad.append(name)


def login(port, email, pw):
    r = requests.post(f"http://127.0.0.1:{port}/api/auth/login", json={"email": email, "password": pw}, headers=B)
    return r, ({**B, "Authorization": "Bearer " + r.json()["access_token"]} if r.ok else None)


def fonts_line(port, H):
    j = requests.get(f"http://127.0.0.1:{port}/api/admin/ops", headers=H, timeout=60).json()
    return j.get("pdf_fonts") or {}, j


# 1. the empty production DB
A = f"http://127.0.0.1:{EMPTY}/api"
check("empty: /api/health 200", requests.get(A + "/health").status_code == 200)
r, H = login(EMPTY, os.environ["OWNER_BOOTSTRAP_EMAIL"], os.environ["OWNER_BOOTSTRAP_PASSWORD"])
check("empty: owner logs in", r.ok, str(r.status_code))
check(
    "empty: demo admin refused",
    login(EMPTY, "admin@kkt.in", os.environ.get("DEMO_PASSWORD", "x"))[0].status_code == 401,
)
counts = {p: requests.get(A + p, headers=H, params={"page_size": 5}).json() for p in
          ["/projects", "/customers", "/bookings", "/master/flat-types", "/master/bank-accounts", "/master/payment-plans"]}  # fmt: skip
check(
    "empty: masters + registers empty", all((v.get("total") or len(v.get("items") or [])) == 0 for v in counts.values())
)
check("empty: reference lists ready", len(requests.get(A + "/master/payment-modes", headers=H).json()["items"]) == 6)
f, ops = fonts_line(EMPTY, H)
check("empty: System Health fonts line", f.get("ok") is WANT_OK, f.get("label", ""))
media = ops.get("supabase_storage") or {}
check(
    "empty: Supabase dormant, health line clear",
    media.get("connected") is not True,
    f"{media.get('tone')}: {media.get('message')}",
)

# 2. a data copy (prod URL, same trimmed files): GST invoice + Universal book PDFs draw ₹
D = f"http://127.0.0.1:{DATA}/api"
r, H2 = login(DATA, "admin@kkt.in", os.environ["DEMO_PASSWORD"])
check("data: login", r.ok, str(r.status_code))
from pymongo import MongoClient  # noqa: E402

db = MongoClient(os.environ["MONGO_URL"])["kkt_simprod_data"]
inv = db.doc_numbers.find_one({"series": "invoice"}, {"_id": 0, "payment_id": 1})  # a payment with a GST tax invoice
pay = {"id": inv["payment_id"]}
x = requests.get(f"{D}/payments/{pay['id']}/document", headers=H2, timeout=120)
check("data: GST invoice PDF builds", x.ok and x.content[:4] == b"%PDF", f"{x.status_code} {len(x.content)} B")
check("data: invoice draws ₹", bool(x.ok and drawable(x.content)), str(drawable(x.content) if x.ok else ""))
j = requests.post(f"{D}/universal/books", headers=H2, json={"preset": "finance", "format": "pdf"}).json()
for _ in range(120):
    j = requests.get(f"{D}/universal/books/{j['id']}", headers=H2).json()
    if j.get("status") in ("done", "failed"):
        break
    time.sleep(2)
pdf = (
    requests.get(f"{D}/universal/books/{j['id']}/file", headers=H2, timeout=120).content
    if j.get("status") == "done"
    else b""
)
check("data: Universal book PDF builds", pdf[:4] == b"%PDF", f"{j.get('status')} {len(pdf)} B")
check("data: book draws ₹", bool(drawable(pdf)) if pdf else False, str(drawable(pdf) if pdf else ""))
f2, _ = fonts_line(DATA, H2)
check("data: System Health fonts line", f2.get("ok") is WANT_OK, f2.get("label", ""))
print(f"{len(bad)} failed" + (f": {bad}" if bad else ""))
sys.exit(1 if bad else 0)
_ = io
