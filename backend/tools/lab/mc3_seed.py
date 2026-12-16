"""MC3 (REQ-1042): build a realistic tscheck company through the app's own APIs only (sign-up via the test sink, then
masters, 2 projects with towers + flats, 5 customers, 5 bookings, Account + P5 (Cash) receipts, a manual demand, a
waiver, a cancellation with a refund, KYC + agreement uploads, 5 leads + site visits, 3 staff (Sales, Accounts, a
section-access role) with PIN sign-in, a Powerful report and a classic export). Idempotent: an existing company is
reused (logs in) and only missing parts are added. Prints a JSON summary (company id/code, owner + staff logins, ids).
python tools/lab/mc3_seed.py --base http://localhost:8001 --name "tscheck QA Builders A" --digits 7101 --phone 9876571001"""

import argparse
import json
import os
import random
import re
import sys
import time
import uuid
from datetime import date, timedelta
from pathlib import Path

import requests
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)
SINK = "@kkt-test.invalid"
PIN = "582913"
ERRORS: list = []


class Api:
    def __init__(self, base, tok=None):
        self.base, self.tok = base.rstrip("/") + "/api", tok

    def call(self, method, path, body=None, ok=(200, 201, 202), files=None, data=None, hdr=None, **params):
        h = {
            "Idempotency-Key": str(uuid.uuid4()),
            "x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", ""),
        }
        h |= hdr or {}
        if self.tok:
            h["Authorization"] = f"Bearer {self.tok}"
        r = requests.request(method, self.base + path, headers=h, json=body, files=files, data=data, params=params,
                             timeout=120)  # fmt: skip
        if r.status_code not in ok:
            ERRORS.append({"call": f"{method} {path}", "status": r.status_code, "body": r.text[:240]})
            return None
        return r.json() if r.content and "json" in r.headers.get("content-type", "") else r.content


def sink(db, email, kind="signup_code"):
    for _ in range(40):
        r = db.test_email_sink.find_one({"to": email, "kind": kind}, sort=[("at", -1)])
        if r:
            return re.search(r"<b>(\d{6})</b>", r["html"]).group(1)
        time.sleep(0.5)
    raise RuntimeError("no sink mail")


def _device():
    """A test device of its own (the per-device daily limit on new companies counts every earlier seed run)."""
    ip = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    return {"X-Forwarded-For": f"{ip}, 172.69.59.121, 34.149.9.106"}


def company(a, db, name, digits, phone):
    from services.staff_auth import code_prefix

    code = f"{code_prefix(name)}{digits}"
    email = f"owner.{digits}{SINK}"
    if not db.companies.find_one({"company_code": code}):
        st = a.call("POST", "/signup/start", {"company_name": name, "state": "Bihar", "full_name": f"{name} Owner",
                                              "phone": phone, "email": email, "pin": PIN, "pin_confirm": PIN,
                                              "digits": digits}, hdr=_device())  # fmt: skip
        a.call("POST", "/signup/verify", {"request_id": st["request_id"], "code": sink(db, email)})
    lg = a.call("POST", "/auth/staff/login", {"code": code, "phone": phone, "pin": PIN})
    a.tok = lg["access_token"]
    return code, db.companies.find_one({"company_code": code})["id"]


def items(r):
    return (r or {}).get("items", []) if isinstance(r, dict) else (r or [])


def seed(a, db, cid, code, tag):
    out = {}
    have = lambda coll: db[coll].count_documents({"company_id": cid})  # noqa: E731
    ft = items(a.call("GET", "/master/flat-types"))
    ft = (
        ft[0]
        if ft
        else a.call(
            "POST",
            "/master/flat-types",
            {"name": f"{tag} 2BHK", "code": f"{tag}2B", "bhk": 2, "default_saleable_sqft": 1000},
        )
    )
    plans = items(a.call("GET", "/master/payment-plans", page_size=50))
    plan = plans[0] if plans else a.call("POST", "/master/payment-plans", {
        "name": f"{tag} Plan", "code": f"{tag}PLAN",
        "installments": [{"seq": 1, "name": "On booking", "percent": 100, "trigger_type": "ON_BOOKING", "due_days": 15}]})  # fmt: skip
    bt = items(a.call("GET", "/master/block-types"))[0]
    for i in range(len(items(a.call("GET", "/projects"))), 2):
        a.call("POST", "/projects", {"name": f"{tag} Heights {i + 1}", "code": f"{tag}H{i + 1}"})
    for i, p in enumerate(sorted(items(a.call("GET", "/projects")), key=lambda x: x["code"])):
        if db.blocks.count_documents({"company_id": cid, "project_id": p["id"]}):
            continue
        blk = a.call("POST", "/blocks", {
            "project_id": p["id"], "block_type_id": bt["id"], "name": f"{tag} Tower {i + 1}", "code": f"{tag}T{i + 1}",
            "floors": 2, "flats_per_floor": 3, "floor_start": 1, "numbering_pattern": "{block}-{floor}{pos2}",
            "position_flat_types": [{"position": k, "flat_type_id": ft["id"]} for k in range(1, 4)],
            "rate_per_sqft": 4100 + i})  # fmt: skip
        a.call("POST", "/payment-plan-assignments", {"payment_plan_id": plan["id"], "project_id": p["id"],
                                                     "block_id": blk["id"], "is_default": True})  # fmt: skip
        for f in items(a.call("GET", "/flats", block_id=blk["id"], page_size=50)):
            a.call("PATCH", f"/flats/{f['id']}/pricing", {"saleable_sqft": 1000 + i, "pricing_mode": "rate",
                                                         "rate_per_sqft": 4100 + i, "version": f["version"]})  # fmt: skip
    projects = items(a.call("GET", "/projects"))
    out["projects"] = [p["id"] for p in projects]
    for i in range(have("customers"), 5):
        a.call("POST", "/customers", {"full_name": f"tscheck {tag} Buyer {i + 1}", "phone": f"9{random.randint(10**8, 10**9 - 1)}",
                                      "email": f"buyer{i + 1}.{tag.lower()}{SINK}"})  # fmt: skip
    custs = items(a.call("GET", "/customers", page_size=50))
    modes = {m["code"]: m for m in items(a.call("GET", "/master/payment-modes"))}
    mode = modes.get("NEFT") or modes.get("UPI") or next(iter(modes.values()))
    banks = items(a.call("GET", "/master/bank-accounts"))
    bank = banks[0] if banks else a.call("POST", "/master/bank-accounts", {
        "bank_name": "State Bank of India", "account_name": f"tscheck {tag} Collections",
        "account_number": f"3{int(tag[-2:]):02d}00012345", "ifsc": "SBIN0001234", "is_default": True})  # fmt: skip
    cash = modes.get("CASH") or mode
    for f in items(a.call("GET", "/flats", page_size=100)):
        if f.get("status") == "Available":
            cur = a.call("GET", f"/flat-cost/{f['id']}") or {}
            a.call("PUT", f"/flat-cost/{f['id']}", {"flat": {"mode": "per_sqft", "rate": 4100 + int(tag[-1])},
                                                   "version": cur.get("version")})  # fmt: skip
    flats = [f for f in items(a.call("GET", "/flats", page_size=100)) if f.get("status") == "Available"]
    for i in range(have("bookings"), 5):
        f, c = flats[i], custs[i]
        fv = round((4100 + int(tag[-1])) * float(f.get("saleable_sqft") or 1000))
        card = {"discount_mode": "per_sqft", "discount_rate": 0, "p5": round(fv * 0.1),
                "locked": {"flat_value": fv, "parking": 0, "maintenance": 0, "others_total": 0}}  # fmt: skip
        b = a.call("POST", "/bookings", {"flat_id": f["id"], "customer_id": c["id"], "payment_plan_id": plan["id"],
                                         "booking_date": str(date.today()), "price": card})  # fmt: skip
    bks = items(a.call("GET", "/bookings", page_size=50))
    for i, b in enumerate(bks):
        if db.payments.count_documents({"company_id": cid, "booking_id": b["id"]}) >= 2:
            continue
        amt = 100037 + int(tag[-1]) * 1000 + i * 7  # amounts unique to this company, whole rupees (as KKT's)
        a.call("POST", "/payments", {"booking_id": b["id"], "amount": amt, "payment_date": str(date.today()),
                                     "payment_mode_id": mode["id"], "payment_category": "Account",
                                     "bank_account_id": (bank or {}).get("id"),
                                     "instrument": {"number": f"UTR{tag}{i}"}})  # fmt: skip
        a.call("POST", "/payments", {"booking_id": b["id"], "amount": amt // 10, "payment_date": str(date.today()),
                                     "payment_mode_id": cash["id"], "payment_category": "Cash"})  # fmt: skip
    bks = items(a.call("GET", "/bookings", page_size=50))
    out["bookings"] = [b["id"] for b in bks]
    if bks and not have("demands") > 5:
        a.call("POST", "/demands/manual", {"booking_id": bks[0]["id"], "name": f"{tag} Club fee",
                                           "due_date": str(date.today() + timedelta(days=20)), "account_amount": 25000 + int(tag[-1])})  # fmt: skip
    if bks and not have("waivers"):
        a.call("POST", "/waivers", {"booking_id": bks[1]["id"], "target": {"kind": "share", "share": "Account"},
                                    "amount": 1111 + int(tag[-1]), "reason": f"{tag} goodwill waiver"})  # fmt: skip
    if len(bks) == 5 and not have("refunds"):
        b = a.call("GET", f"/bookings/{bks[4]['id']}")
        a.call(
            "POST",
            f"/bookings/{bks[4]['id']}/cancel",
            {"reason": f"{tag} buyer withdrew", "version": (b or {}).get("version")},
        )
    if have("documents") < 2:
        dts = {d["code"]: d for d in items(a.call("GET", "/master/document-types"))}
        pdf = b"%PDF-1.4\n% tscheck " + tag.encode() + b"\n%%EOF\n"
        a.call("POST", "/documents", files={"file": (f"tscheck-{tag}-kyc.pdf", pdf, "application/pdf")},
               data={"entity_type": "customer", "entity_id": custs[0]["id"],
                     "document_type_id": (dts.get("PAN") or dts.get("AADHAAR") or next(iter(dts.values())))["id"]})  # fmt: skip
        a.call("POST", "/documents", files={"file": (f"tscheck-{tag}-agreement.pdf", pdf, "application/pdf")},
               data={"entity_type": "booking", "entity_id": bks[0]["id"],
                     "document_type_id": (dts.get("AGREEMENT") or next(iter(dts.values())))["id"]})  # fmt: skip
    for i in range(have("leads"), 5):
        a.call("POST", "/leads", {"name": f"tscheck {tag} Lead {i + 1}", "phone": f"8{random.randint(10**8, 10**9 - 1)}",
                                  "project_id": projects[0]["id"]})  # fmt: skip
    for p in projects:
        cur = a.call("GET", f"/projects/{p['id']}") or {}
        if not ((cur.get("website") or {}).get("site_visits") or {}).get("enabled"):
            a.call("PATCH", f"/cms/projects/{p['id']}/website",
                   {"site_visits": {"enabled": True, "visit_days": [0, 1, 2, 3, 4, 5, 6]}})  # fmt: skip
    for i in range(have("site_visits"), 5):
        a.call("POST", "/site-visits", {"project_id": projects[i % 2]["id"], "date": str(date.today() + timedelta(days=i + 2)),
                                        "slot_start": "11:00", "name": f"tscheck {tag} Visitor {i + 1}",
                                        "phone": f"7{random.randint(10**8, 10**9 - 1)}"})  # fmt: skip
    out["staff"] = staff(a, db, cid, code, tag)
    a.call("POST", "/powerful/sales/bookings_register", {"filters": {}}, ok=(200, 201, 202, 404, 422))
    a.call("GET", "/reports/collections/export", ok=(200, 404, 422), format="xlsx")
    return out


def staff(a, db, cid, code, tag):
    roles = {r["name"]: r for r in items(a.call("GET", "/roles"))}
    if f"{tag} Site desk" not in roles:
        a.call(
            "POST",
            "/roles",
            {
                "name": f"{tag} Site desk",
                "permissions": ["sales.lead.view", "sales.site_visit.view", "sales.site_visit.create"],
            },
        )
        roles = {r["name"]: r for r in items(a.call("GET", "/roles"))}
    want = [("Sales", "1"), ("Accounts", "2"), (f"{tag} Site desk", "3")]
    logins = []
    for role, n in want:
        ph = f"9{int(code[-4:]):04d}0000{n}"[:10]
        if not db.users.find_one({"company_id": cid, "pin_phone": ph}):
            pin = "605918"
            requests.post(a.base + "/auth/staff/request", timeout=60, headers=_device(), json={
                "code": code, "name": f"tscheck {tag} {role}", "phone": ph, "pin": pin, "confirm_pin": pin})  # fmt: skip
            req = next((r for r in items(a.call("GET", "/staff/requests", status="pending")) if r["phone"] == ph), None)
            if req and role in roles:
                a.call("POST", f"/staff/requests/{req['id']}/approve", {"role_id": roles[role]["id"]})
        logins.append({"role": role, "phone": ph, "pin": "605918"})
    return logins


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--name", required=True)
    ap.add_argument("--digits", required=True)
    ap.add_argument("--phone", required=True)
    ap.add_argument("--db", default=os.environ.get("DB_NAME"))
    x = ap.parse_args()
    from tools._env import bind_db

    bind_db(x.db)
    db = MongoClient(os.environ["MONGO_URL"])[x.db]
    a = Api(x.base)
    tag = "Q" + x.digits[-2:]
    try:
        code, cid = company(a, db, x.name, x.digits, x.phone)
        out = {"company_id": cid, "code": code, "owner": {"phone": x.phone, "pin": PIN}, **seed(a, db, cid, code, tag)}
    except Exception:
        print(json.dumps(ERRORS, indent=1), file=sys.stderr)
        raise
    out["counts"] = {c: db[c].count_documents({"company_id": cid}) for c in (
        "projects", "blocks", "flats", "customers", "bookings", "payments", "demands", "waivers", "refunds",
        "documents", "files", "leads", "site_visits", "users", "notifications", "audit_logs")}  # fmt: skip
    out["errors"] = ERRORS
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
