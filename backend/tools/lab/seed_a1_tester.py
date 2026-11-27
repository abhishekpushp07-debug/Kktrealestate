"""Phase A1: seed facts for the independent tester (preview, through the API, idempotent).
Adds one Account-only login (the Accounts role without P5) and prints the facts the journeys need."""

import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _env import DEMO_PASSWORD  # noqa: E402

BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/") + "/api"
P5 = "reports.cash_vs_account.view"
ROLE, EMAIL = "Accounts (Account only)", "accounts.ao@kkt.in"


def main():
    tok = requests.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD}, timeout=30)
    h = {"Authorization": f"Bearer {tok.json()['access_token']}"}
    roles = requests.get(f"{BASE}/roles?page_size=100", headers=h, timeout=30).json()["items"]
    role = next((r for r in roles if r["name"] == ROLE), None)
    if not role:
        acc = next(r for r in roles if r["name"] == "Accounts")
        acc = requests.get(f"{BASE}/roles/{acc['id']}", headers=h, timeout=30).json()
        body = {"name": ROLE, "description": "Accounts without P5: Account figures only (A1 tester)"}
        body["permissions"] = [p for p in acc["permissions"] if p != P5]
        r = requests.post(f"{BASE}/roles", json=body, headers=h, timeout=30)
        assert r.status_code == 201, r.text
        role = r.json()
    users = requests.get(f"{BASE}/users?search={EMAIL}", headers=h, timeout=30).json()["items"]
    if not any(u["email"] == EMAIL for u in users):
        body = {"name": "Asha (Account only)", "email": EMAIL, "password": DEMO_PASSWORD, "role_id": role["id"]}
        r = requests.post(f"{BASE}/users", json=body, headers=h, timeout=30)
        assert r.status_code == 201, r.text
    ao = requests.post(f"{BASE}/auth/login", json={"email": EMAIL, "password": DEMO_PASSWORD}, timeout=30)
    ah = {"Authorization": f"Bearer {ao.json()['access_token']}"}
    meta = requests.get(f"{BASE}/powerful/meta", headers=ah, timeout=60).json()
    print("Account-only login:", EMAIL, "role:", ROLE, "account_only:", meta["account_only"])
    f = {"from_date": "2026-02-01", "to_date": None}
    r2 = requests.post(f"{BASE}/powerful/fin/FIN-2", json={"filters": f}, headers=h, timeout=120).json()
    print("FIN-2", r2["from_date"], "→", r2["to_date"], "collected", r2["totals"]["collected"])
    for x in r2["in_hand"] + r2["bounced"]:
        print("  ", x["kind"], x["receipt"], x["customer"], x["flat"], x["bank"], x["day"], x["amount"])
    r3 = requests.post(f"{BASE}/powerful/fin/FIN-3", json={"filters": {}}, headers=h, timeout=120).json()
    d90 = [x for x in r3["debtors"] if x["d90"]]
    print("FIN-3 total due", r3["totals"]["due"], "90+", r3["totals"]["d90"], "bookings", len(d90))
    for x in sorted(d90, key=lambda x: -x["d90"])[:3]:
        print("  ", x["customer"], x["flat"], x["tower"], "90+", x["d90"], "oldest", x["oldest_bill"], x["oldest_due"])
    refund_awaiting(h)
    r5 = requests.post(f"{BASE}/powerful/fin/FIN-2", json={"filters": {"from_date": "2026-10-01", "to_date": "2026-10-31"}},
                       headers=h, timeout=120).json()  # fmt: skip
    print("Home-loan money, October 2026 (FIN-2 period 2026-10-01 → 2026-10-31):", r5["totals"]["loan"])


REASON = "A1 tester: cancelled, refund awaiting"


def refund_awaiting(h):
    """A1-c: one cancelled booking whose refund is still to be paid (FIN-1 Refunds owed drill). Idempotent by reason."""
    r1 = requests.post(f"{BASE}/powerful/fin/FIN-1/drill", json={"by": "flow", "id": "refund", "filters": {}},
                       headers=h, timeout=120).json()  # fmt: skip
    if not r1["count"]:
        r3 = requests.post(f"{BASE}/powerful/fin/FIN-3", json={"filters": {}}, headers=h, timeout=120).json()
        owing = {x["booking_id"] for x in r3["debtors"]}
        top = requests.post(f"{BASE}/powerful/fin/FIN-1/drill", json={"by": "all", "id": None, "filters": {}},
                            headers=h, timeout=120).json()["rows"]  # fmt: skip
        pick = next(x for x in sorted(top, key=lambda x: x.get("received", 0))
                    if x.get("received", 0) > 0 and x["booking_id"] not in owing)  # fmt: skip
        r = requests.post(
            f"{BASE}/bookings/{pick['booking_id']}/cancel", json={"reason": REASON}, headers=h, timeout=60
        )
        assert r.status_code == 200, r.text
        r1 = requests.post(f"{BASE}/powerful/fin/FIN-1/drill", json={"by": "flow", "id": "refund", "filters": {}},
                           headers=h, timeout=120).json()  # fmt: skip
    for x in r1["rows"]:
        print("Refund awaiting:", x["_d"]["title"], x["_d"]["sub"], "owed", x["due"])


if __name__ == "__main__":
    main()
