"""phase-oa2 labs (scratch copies only): the people, their website sessions and linked owner-app devices.
Persons: owner (Owner), admin (Super Admin), accounts (Accounts role made P5-less), partner (Project Admin, one
project), sales (Sales + Flat Status Board only: cannot open FIN-3). Lab DB writes: PINs, role ticks, links."""

import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
V1, ADM = "/api/owner-app/v1", "/api/owner-app/admin"
BY = {"x-rate-limit-bypass": "kkt-test-bypass-local"}
PIN = "582913"
P5_PERMS = {"reports.cash_vs_account.view", "reports.cash_vs_account.export"}
LINK, INV1 = "ownerapp.phone.link", "reports.inventory_control.view"
EMAILS = {
    "admin": "admin@kkt.in",
    "accounts": "accounts@kkt.in",
    "partner": "projectadmin@kkt.in",
    "sales": "sales@kkt.in",
}
SECTION = {"FIN-1": "fin", "FIN-2": "fin", "FIN-3": "fin", "INV-1": "inv", "PRJ-1": "prj"}
_IPS = itertools.count(1)


def ip():
    n = next(_IPS)
    return {"X-Forwarded-For": f"10.88.{n // 250}.{n % 250 + 1}, 10.0.0.1, 10.0.0.2"}


class Lab:
    def __init__(self, base: str, dbname: str):
        from tools._env import bind_db

        bind_db(dbname)
        from pymongo import MongoClient

        self.B, self.dbname = base.rstrip("/"), dbname
        self.db = MongoClient(os.environ["MONGO_URL"], maxPoolSize=8)[dbname]
        self.owner_email = os.environ["OWNER_BOOTSTRAP_EMAIL"].lower()
        self.owner = self.db.users.find_one({"email": self.owner_email})
        self.home = self.owner["company_id"]
        co = self.db.companies.find_one({"id": self.home})
        if not co.get("company_code"):  # the volume archive predates B3 company codes: give it KKT's (lab copy only)
            self.db.companies.update_one({"id": self.home}, {"$set": {"company_code": "KK0001"}})
        self.code = co.get("company_code") or "KK0001"
        self.s = requests.Session()
        self.tok, self.phone, self.keys = {}, {}, {}

    def call(self, m, path, tok=None, body=None, params=None, hdr=None):
        h = {**(hdr or {}), **({"Authorization": "Bearer " + tok} if tok else {})}
        r = self.s.request(m, self.B + path, json=body, params=params, headers=h, timeout=300)
        who = next((w for w, t in self.tok.items() if t == tok), None) if tok else None
        if r.status_code == 401 and who and "TOKEN_EXPIRED" in r.text:  # the run outlives the 15-min access token
            self.tok[who] = self.login(who)
            h["Authorization"] = "Bearer " + self.tok[who]
            r = self.s.request(m, self.B + path, json=body, params=params, headers=h, timeout=300)
        return r.status_code, (r.json() if "json" in r.headers.get("content-type", "") else {}), r

    def login(self, who: str) -> str:
        if who == "owner":
            mint = subprocess.run([sys.executable, "tools/mint_test_session.py", "--email", self.owner_email, "--minutes", "120",
                                   "--reason", "oa2 lab"], capture_output=True, text=True, env={**os.environ, "DB_NAME": self.dbname})  # fmt: skip
            rt = json.loads(mint.stdout[mint.stdout.index("{") :])["kkt_rt"]
            return requests.post(
                self.B + "/api/auth/refresh", json={"refresh_token": rt}, headers=BY, timeout=60
            ).json()["access_token"]
        r = requests.post(self.B + "/api/auth/login", json={"email": EMAILS[who], "password": os.environ["TEST_PASSWORD"]},
                          headers=BY, timeout=60)  # fmt: skip
        return r.json()["access_token"]

    def user(self, who: str) -> dict:
        return self.owner if who == "owner" else self.db.users.find_one({"email": EMAILS[who]})

    def tick(self, who: str, add=(), drop=()):
        """The Owner edits a role on the website (lab copy): the same PATCH Settings → Roles makes."""
        u = self.user(who)
        role = self.db.roles.find_one({"id": u.get("role_id")})
        perms = sorted((set(role["permissions"]) | set(add)) - set(drop))
        st, js, _ = self.call(
            "PATCH",
            f"/api/roles/{role['id']}",
            self.tok["owner"],
            {"permissions": perms, "version": role.get("version")},
        )
        assert st == 200, (who, st, js)

    def people(self, who=("owner", "admin", "accounts", "partner", "sales")):
        self.tok["owner"] = self.login("owner")
        self.tick("accounts", add=(LINK, INV1), drop=P5_PERMS)
        self.tick("partner", add=(LINK,))
        self.tick("sales", add=(LINK, INV1))
        for i, w in enumerate(who):
            self.phone[w] = f"90000000{i + 1:02d}"
            self.pin_login(self.user(w), self.phone[w])
            self.tok[w] = self.tok.get(w) or self.login(w)

    def pin_login(self, u: dict, phone: str):
        from services.staff_auth import hash_pin

        self.db.users.update_one({"id": u["id"]}, {"$set": {"pin_phone": phone, "pin_hash": hash_pin(PIN), "pin_temp": False, "pin_failed": 0,
                                                          "pin_locked_until": None, "is_active": True}})  # fmt: skip

    def link(self, who: str, dev: str, phone: str | None = None) -> str:
        body = {
            "company_code": self.code,
            "phone": phone or self.phone[who],
            "pin": PIN,
            "device_id": dev,
            "device_name": dev,
        }
        st, js, _ = self.call("POST", V1 + "/link", body=body, hdr=ip())
        assert st == 200, (who, st, js)
        lid = self.db.owner_app_links.find_one({"device_id": dev}, sort=[("asked_at", -1)])["id"]
        st2, j2, _ = self.call("POST", f"{ADM}/links/{lid}/approve", self.tok["owner"])
        st3, k, _ = self.call("GET", V1 + "/link", js["poll_secret"])
        assert st2 == 200 and st3 == 200 and k.get("token"), (st2, j2, st3, k)
        return k["token"]

    def app(self, key: str, rid: str, params=None):
        return self.call("GET", f"{V1}/reports/{rid}", key, params=params)

    def web(self, who: str, code: str, filters: dict) -> dict:
        st, js, _ = self.call("POST", f"/api/powerful/{SECTION[code]}/{code}", self.tok[who], {"filters": filters})
        assert st == 200, (who, code, filters, st, str(js)[:300])
        return js


def undrill(x):
    """OA-DR: the app answer without its drill tokens (the website has none; tokens are not figures)."""
    if isinstance(x, dict):
        return {k: undrill(v) for k, v in x.items() if k != "drill"}
    if isinstance(x, list):
        return [undrill(v) for v in x]
    return x


def app_params(filters: dict, **extra) -> list:
    out = [(k, x) for k, v in filters.items() for x in (v if isinstance(v, list) else [v])]
    return out + [(k, v) for k, v in extra.items() if v is not None]


def wait(r) -> bool:
    """429 SLOW_DOWN → sleep Retry-After (the app's own behaviour); True when the call should be repeated."""
    if r.status_code != 429:
        return False
    time.sleep(int(r.headers.get("Retry-After") or 5) + 0.2)
    return True
