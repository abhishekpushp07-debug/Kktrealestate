"""MC3 shared helpers: sessions for TS7101 (A), TS7202 (B) and KKT; read-only snapshots of their records."""
import os, time, json, subprocess, httpx
from pymongo import MongoClient

API = "http://localhost:8001/api"
DB = MongoClient("mongodb://localhost:27017").test_database
A = ("TS7101", "9876571001", "582913")
B = ("TS7202", "9876572002", "582913")
A_SALES = ("TS7101", "9710100001", "605918")
_tok = {}


def _pw():
    for l in open("/app/backend/.env"):
        if l.startswith("DEMO_PASSWORD="):
            return l.split("=", 1)[1].strip().strip('"')


def _post(path, body):
    for _ in range(6):
        r = httpx.post(API + path, json=body, timeout=60)
        if r.status_code != 429:
            return r
        time.sleep(int((r.json() or {}).get("retry_after", 10)) + 1)
    return r


def tok(who, fresh=False):
    if who in _tok and not fresh:
        return _tok[who]
    if who == "kkt":
        r = _post("/auth/login", {"email": "admin@kkt.in", "password": _pw()})
    elif who.startswith("kkt:"):
        r = _post("/auth/login", {"email": who[4:], "password": _pw()})
    else:
        c, p, pin = {"A": A, "B": B, "AS": A_SALES}[who]
        r = _post("/auth/staff/login", {"code": c, "phone": p, "pin": pin})
    assert r.status_code == 200, r.text[:300]
    _tok[who] = r.json()["access_token"]
    return _tok[who]


def cli(who, fresh=False):
    return httpx.Client(base_url=API, headers={"Authorization": "Bearer " + tok(who, fresh)}, timeout=120)


def items(r):
    d = r.json()
    return d if isinstance(d, list) else (d.get("items") or d.get("rows") or d.get("results") or [])


def cid(code):
    return DB.companies.find_one({"company_code": code})["id"]


def kkt_cid():
    return DB.companies.find_one({"company_code": "KK0001"})["id"]


def one(coll, company_id, **q):
    return DB[coll].find_one({"company_id": company_id, **q}, {"_id": 0})


def mint_platform():
    env = dict(l.split("=", 1) for l in open(f"/proc/{_pid()}/environ").read().split("\0") if "=" in l)
    out = subprocess.run(
        ["python", "tools/mint_test_session.py", "--email", env["OWNER_BOOTSTRAP_EMAIL"], "--minutes", "30",
         "--reason", "tscheck MC3 suspend B test"],
        cwd="/app/backend", capture_output=True, text=True, timeout=120,
    ).stdout
    rt = json.loads(out[out.index("{"):])["kkt_rt"]
    r = httpx.post(API + "/auth/refresh", json={"refresh_token": rt}, timeout=60)
    assert r.status_code == 200, r.text[:300]
    return httpx.Client(base_url=API, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=120)


def _pid():
    return subprocess.run("pgrep -f 'uvicorn.*8001' | head -1", shell=True, capture_output=True, text=True).stdout.strip()
