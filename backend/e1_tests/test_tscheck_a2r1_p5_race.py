import json, os, random
from concurrent.futures import ThreadPoolExecutor
import httpx
from conftest import BASE, _pw
from _a2 import walk, P5_RE
WMARK = "/app/backend/e1_tests/tscheck_a2r1_nowaiver_user.json"
MONEY = {"deal", "received", "forfeited", "refund_owed", "refund_paid", "refund_payable"}
def _tok(e): return httpx.post(f"{BASE}/auth/login", json={"email": e, "password": _pw()}, timeout=30).json()["access_token"]
def test_interleaved_admin_vs_account_only():
    users = {"admin": _tok("admin@kkt.in"), "ao": _tok("accounts.ao@kkt.in")}
    if os.path.exists(WMARK): users["nw"] = _tok(json.load(open(WMARK))["email"])
    reqs = []
    for i in range(16):
        for u in users:
            reqs += [(u, "/powerful/cus/CUS-5", {"filters": {}}), (u, "/powerful/cus/CUS-1", {"filters": {}}),
                     (u, "/powerful/cus/CUS-5/drill", {"by": "cube", "id": random.choice(["cancel", "owed", "paid"]), "filters": {}}),
                     (u, "/powerful/cus/CUS-1/drill", {"by": "all", "id": None, "filters": {}})]
    reqs += [(u, "/powerful/cus/CUS-5/export/xlsx", {"filters": {}}) for u in ("admin", "ao", "admin", "ao")]
    random.shuffle(reqs)
    def go(x):
        u, p, b = x
        import time
        for k in range(6):
            r = httpx.post(BASE + p, json=b, headers={"Authorization": "Bearer " + users[u]}, timeout=180)
            if r.status_code != 429: break
            time.sleep(2 + 2 * k)
        return u, p, b, r.status_code, (r.json() if "json" in r.headers.get("content-type", "") else None)
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(go, reqs))
    leaks = []
    for u, p, b, st, j in res:
        if u == "admin" or j is None: continue
        if st != 200: leaks.append((u, p, b, st)); continue
        rows = j.get("cancellations", []) + [r for r in j.get("rows", []) if r.get("k_kind") == "cancel"]
        for r in rows:
            if MONEY & set(r): leaks.append((u, p, b, "money keys", sorted(MONEY & set(r)), r.get("booking")))
        for k in ("forfeited",):
            if k in (j.get("totals") or {}): leaks.append((u, p, b, "totals.forfeited"))
        for pth, s in walk(j):
            if P5_RE.search(s) and "Ganesh" not in s: leaks.append((u, p, b, pth, s[:60]))
        if u == "nw" and (j.get("waivers") or any(r.get("k_kind") == "waiver" for r in j.get("rows", []))): leaks.append((u, p, b, "waiver rows"))
    print("requests", len(res))
    assert len(res) >= 40 and not leaks, leaks[:5]
