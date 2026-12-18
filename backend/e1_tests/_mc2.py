"""MC2 shared helpers: one tscheck company created via API, cached in a json file (rerun-safe)."""
import os, re, json, time, random, httpx
from pymongo import MongoClient

BASE = "http://localhost:8001/api"
DB = MongoClient("mongodb://localhost:27017").test_database
CACHE = os.path.join(os.path.dirname(__file__), "tscheck_mc2_company.json")
A = {"code": "TS4821", "phone": "9876501001", "pin": "582913", "email": "owner.alpha@kkt-test.invalid"}
B = {"code": "TS5932", "phone": "9876502002", "pin": "639174", "email": "owner.beta@kkt-test.invalid"}


def post(path, body, token=None, **kw):
    h = {"Authorization": "Bearer " + token} if token else {}
    for _ in range(6):
        r = httpx.post(BASE + path, json=body, headers=h, timeout=60, **kw)
        if r.status_code != 429:
            return r
        time.sleep(int((r.json() or {}).get("retry_after", 10)) + 1)
    return r


def cli(token):
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + token}, timeout=90)


def staff_login(code, phone, pin):
    r = post("/auth/staff/login", {"code": code, "phone": phone, "pin": pin})
    return r


def staff_cli(code, phone, pin):
    r = staff_login(code, phone, pin)
    assert r.status_code == 200, r.text[:300]
    return cli(r.json()["access_token"])


def sink_code(email):
    d = DB.test_email_sink.find_one({"to": email, "kind": "signup_code"}, sort=[("at", -1)])
    assert d, "no sink mail for " + email
    return re.search(r"<b>\s*(\d{6})\s*</b>", d["html"]).group(1)


def sink_reset_token(email, after=None):
    q = {"to": email, "kind": "owner_reset"}
    if after:
        q["at"] = {"$gt": after}
    d = DB.test_email_sink.find_one(q, sort=[("at", -1)])
    if not d:
        return None
    m = re.search(r"owner-reset\?t=([A-Za-z0-9_\-\.%]+)", d["html"])
    return m.group(1) if m else None


def rand_phone():
    return "98765" + str(random.randint(10000, 99999))


def company():
    """Create (once) tscheck company via API; return dict with code/phone/pin/email/token."""
    if os.path.exists(CACHE):
        c = json.load(open(CACHE))
        r = staff_login(c["code"], c["phone"], c["pin"])
        if r.status_code == 200:
            c["token"] = r.json()["access_token"]
            return c
    suf = random.randint(1000, 9999)
    c = {"name": f"tscheck Gamma {suf}", "phone": rand_phone(), "pin": "730518",
         "email": f"owner.gamma{suf}@kkt-test.invalid"}
    for _ in range(5):
        digits = f"{random.randint(1000, 9999)}"
        if httpx.get(BASE + "/signup/code", params={"name": c["name"], "digits": digits}).json().get("available"):
            break
    r = post("/signup/start", {"company_name": c["name"], "state": "Bihar", "full_name": "tscheck Gamma Owner",
                               "phone": c["phone"], "email": c["email"], "pin": c["pin"], "pin_confirm": c["pin"],
                               "digits": digits})
    assert r.status_code == 200, r.text[:400]
    c["start"] = r.json()
    rid = c["start"].get("request_id")
    v = post("/signup/verify", {"request_id": rid, "code": sink_code(c["email"])})
    assert v.status_code == 200, v.text[:400]
    c["verify"] = {k: v.json().get(k) for k in v.json() if "token" not in k}
    c["code"] = v.json().get("company_code") or (v.json().get("company") or {}).get("code") or c["start"].get("code")
    c["token"] = v.json().get("access_token")
    json.dump({k: v for k, v in c.items() if k != "token"}, open(CACHE, "w"), default=str)
    return c
