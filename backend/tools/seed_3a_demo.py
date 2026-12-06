"""Phase 3A REQ-544: agreement-gate demo bookings on preview, only through the normal audited API paths.

Idempotent (each scenario is found again by its remark). Run: python tools/seed_3a_demo.py [--base URL]"""

import argparse
import hashlib
import os
import sys
import uuid
from datetime import date, timedelta

import requests

BYPASS = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}
# No backdating (the API dates a booking's walk-in lead today): each plan's stages fall due on the booking date
PLANS = {
    "3ADEMO50": ("3A demo · 50 % due at booking", (0, 365, 400)),
    "3ADEMO90": ("3A demo · 90 % due at booking", (0, 0, 0)),
}
PDF = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[]/Count 0>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"
# scenario → (plan, steps after booking)
SCENARIOS = {
    "at 50 %": ("3ADEMO50", []),
    "at 90 % with held": ("3ADEMO90", []),
    "Ready": ("3ADEMO50", ["ask", "pay"]),
    "Signed": ("3ADEMO50", ["ask", "pay", "sign"]),
    "Registered": ("3ADEMO50", ["ask", "pay", "sign", "register"]),
    "override": ("3ADEMO50", ["override"]),
}


class Api:
    def __init__(self, base):
        self.A = base.rstrip("/") + "/api"
        pw = os.environ["DEMO_PASSWORD"]
        r = requests.post(
            f"{self.A}/auth/login", json={"email": "admin@kkt.in", "password": pw}, headers=BYPASS, timeout=30
        )
        self.h = {**BYPASS, "Authorization": f"Bearer {r.json()['access_token']}"}

    def get(self, p, **k):
        r = requests.get(self.A + p, headers=self.h, params=k, timeout=90)
        r.raise_for_status()
        return r.json()

    def post(self, p, body):
        r = requests.post(self.A + p, json=body, headers={**self.h, "Idempotency-Key": uuid.uuid4().hex}, timeout=120)
        if r.status_code >= 400:
            raise SystemExit(f"POST {p} → {r.status_code} {r.text[:300]}")
        return r.json()


def plan(api, project_id, block_id, code):
    have = [p for p in api.get("/master/payment-plans", page_size=200)["items"] if p.get("code") == code]
    if have:
        pl = have[0]
    else:
        name, days = PLANS[code]
        ins = [{"seq": 1, "name": "On booking", "percent": 10, "trigger_type": "ON_BOOKING"}] + [
            {"seq": i, "name": n, "percent": p, "trigger_type": "DAYS_AFTER_BOOKING", "trigger_days": d}
            for (i, n, p), d in zip(((2, "Plinth", 40), (3, "Slab 5", 20), (4, "Slab 10", 20)), days)
        ]
        ins.append(
            {"seq": 5, "name": "Possession", "percent": 10, "trigger_type": "ON_DATE", "trigger_date": "2099-01-01"}
        )
        pl = api.post("/master/payment-plans", {"name": name, "code": code, "installments": ins})
    try:
        api.post(
            "/payment-plan-assignments", {"payment_plan_id": pl["id"], "project_id": project_id, "block_id": block_id}
        )
    except SystemExit as e:
        if "409" not in str(e) and "already" not in str(e).lower():
            raise
    return pl["id"]


def ready_flats(api, project_id):
    for f in api.get("/flats", project_id=project_id, status="Available", page_size=200)["items"]:
        if f.get("booking_id") or not f.get("saleable_sqft"):
            continue
        c = api.get(f"/flat-cost/{f['id']}")
        if c.get("ready"):
            yield f, c["totals"]


def upload_paper(api, b):
    init = api.post(
        "/uploads/init",
        {"filename": "agreement.pdf", "size": len(PDF), "entity_type": "booking", "entity_id": b["id"]}
        | {"project_id": b["project_id"], "booking_id": b["id"], "kind": "agreement"},
    )
    hdr = {**api.h, "X-Part-Sha256": hashlib.sha256(PDF).hexdigest(), "Content-Type": "application/octet-stream"}
    requests.put(f"{api.A}/uploads/{init['id']}/parts/1", data=PDF, headers=hdr, timeout=60).raise_for_status()
    return api.post(f"/uploads/{init['id']}/complete", {})["id"]


def plans_on_all_towers(api, proj):
    """3A testers: the 3ADEMO plans assigned on every tower of the project (audited plan-assignment API)."""
    for blk in api.get("/blocks", project_id=proj["id"], page_size=50)["items"]:
        for code in ("3ADEMO", *PLANS):
            if code == "3ADEMO" and not any(
                p.get("code") == code for p in api.get("/master/payment-plans", page_size=200)["items"]
            ):
                continue
            plan(api, proj["id"], blk["id"], code)
        print("3ADEMO plans on", blk["name"])


def run(base, all_towers=False):
    api = Api(base)
    proj = next(p for p in api.get("/projects", page_size=50)["items"] if p["code"] == "SGH")
    if all_towers:
        return plans_on_all_towers(api, proj)
    mine = {b.get("remarks"): b for b in api.get("/bookings", project_id=proj["id"], page_size=200)["items"]}
    custs = [c for c in api.get("/customers", page_size=50)["items"]]
    flats = ready_flats(api, proj["id"])
    modes = {m["code"]: m["id"] for m in api.get("/master/payment-modes")["items"]}
    out = []
    for i, (name, (code, steps)) in enumerate(SCENARIOS.items()):
        tag = f"3A demo: {name}"
        if tag in mine:
            out.append((name, mine[tag]["booking_number"], "kept"))
            continue
        f, t = next(flats)
        pid = plan(api, proj["id"], f["block_id"], code)
        total = t["flat"] + t["parking"]
        body = {
            "flat_id": f["id"],
            "customer_id": custs[i % len(custs)]["id"],
            "booking_date": date.today().isoformat(),
            "payment_plan_id": pid,
            "remarks": tag,
            "price": {
                "discount_mode": "per_sqft",
                "discount_rate": 0,
                "p5": round(total * 0.6),
                "locked": {k: t[k] for k in ("parking", "maintenance", "others_total")} | {"flat_value": t["flat"]},
            },
        }
        b = api.post("/bookings", body)
        bid, today = b["id"], date.today().isoformat()
        for st in steps:
            if st == "ask":
                api.post(
                    f"/bookings/{bid}/agreement/ask-p5", {"due_date": (date.today() + timedelta(days=7)).isoformat()}
                )
            elif st == "pay":
                left = api.get(f"/bookings/{bid}/agreement")["p5_left_paise"]
                api.post(
                    "/payments",
                    {"booking_id": bid, "amount": left / 100, "payment_date": today, "payment_mode_id": modes["CASH"]}
                    | {"remarks": "3A demo: full P5", "allocation": "auto"},
                )
            elif st in ("sign", "override"):
                ag = {"signed_on": today, "mode": "In person", "paper_file_ids": [upload_paper(api, b)]}
                if st == "override":
                    ag["override_reason"] = "Demo: owner allowed signing before P5 is cleared"
                api.post(f"/bookings/{bid}/agreement", ag)
            elif st == "register":
                api.post(
                    f"/bookings/{bid}/agreement/registration",
                    {"registered_on": today, "registration_no": "DEMO/3A/001", "sub_registrar": "Pune 4"},
                )
        out.append((name, b["booking_number"], api.get(f"/bookings/{bid}/agreement")["status"]))
    for r in out:
        print(" · ".join(map(str, r)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--plans-on-all-towers", action="store_true")
    a = ap.parse_args()
    sys.exit(run(a.base, a.plans_on_all_towers))
