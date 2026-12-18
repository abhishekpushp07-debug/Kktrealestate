"""A4 Q-154 (lab, read-only): PRJ-2's unbilled list vs the dues engine's own instalment state, over ALL live bookings.
The engine side asks dues_engine._raised_state() per booking (it reads its own demands), and the tower's stage status;
the PRJ side is the API. Every (booking, instalment) pair must land in the same state. Usage: DB_NAME=<copy> a4_q154.py BASE"""

import asyncio
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from db import db
from services import dues_engine as DE

API = sys.argv[1].rstrip("/") + "/api"


async def engine() -> dict:
    blocks = {b["id"]: {s["stage_id"]: s for s in b.get("construction_stages") or []}
              async for b in db.blocks.find({"is_active": {"$ne": False}}, {"_id": 0, "id": 1, "construction_stages": 1})}  # fmt: skip
    out = {}
    async for bk in db.bookings.find({"status": {"$in": ["Active", "Completed"]}}, {"_id": 0, "money_snapshot": 0}):
        st = blocks.get(bk["block_id"])
        if st is None:
            continue
        raised, _, _ = await DE._raised_state(bk)
        for ins in (bk.get("payment_plan_snapshot") or {}).get("installments") or []:
            sid = ins.get("trigger_stage_id")
            if ins.get("trigger_type") not in ("ON_STAGE", "ON_POSSESSION") or sid not in st:
                continue
            done = st[sid].get("status") == "Completed"
            out[(bk["id"], ins["seq"])] = "billed" if ins["seq"] in raised else "unbilled" if done else "pending"
    return out


def prj(h) -> dict:
    r = requests.post(f"{API}/powerful/prj/PRJ-2/drill", json={"filters": {}, "by": "all"}, headers=h, timeout=300)
    assert r.status_code == 200, r.text[:200]
    return r.json()


async def main():
    t = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
    h = {"Authorization": f"Bearer {t.json()['access_token']}"}
    from reports_powerful import prj as P

    eng = await engine()
    user = requests.get(
        f"{API}/auth/me", headers=h
    ).json()  # the same user, role scope and permissions the API resolves
    towers = await P._towers(user, {})
    mine = {(i["booking_id"], i["seq"]): i["state"] for i in await P.instalments(user, {}, towers)}
    api_unb = {(r["booking_id"], r["seq"]) for r in requests.post(f"{API}/powerful/prj/PRJ-2", json={"filters": {}},
                                                                   headers=h, timeout=300).json()["unbilled"]}  # fmt: skip
    eng_unb = {k for k, v in eng.items() if v == "unbilled"}
    dis = [k for k in eng.keys() | mine.keys() if eng.get(k) != mine.get(k)]
    print(f"live bookings' stage instalments: engine {len(eng)}, PRJ {len(mine)}")
    print("states (engine):", {s: sum(1 for v in eng.values() if v == s) for s in ("billed", "unbilled", "pending")})
    print(f"unbilled: engine {len(eng_unb)}, PRJ-2 API {len(api_unb)}, symmetric difference {len(eng_unb ^ api_unb)}")
    print(f"Q-154 disagreements: {len(dis) + len(eng_unb ^ api_unb)}")
    for k in dis[:10]:
        print("  ", k, "engine", eng.get(k), "PRJ", mine.get(k))
    sys.exit(1 if dis or eng_unb ^ api_unb else 0)


asyncio.run(main())
