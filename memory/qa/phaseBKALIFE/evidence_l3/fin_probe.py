"""TIE2 probe: the FIN-2 'collected' query on each fin copy: the winning plan and the mode order the website code sees."""
import json, sys
sys.path.insert(0, "/root/bkal3wt/backend")
from datetime import date
from pymongo import MongoClient
from services import definitions as D
c = MongoClient("mongodb://127.0.0.1:27141")
t = date.today().isoformat(); fr = t[:8] + "01"
out = {}
for X in "wac":
    db = c[f"kkt_fingold_b5a{X}"]
    home = db.companies.find_one({}, sort=[("created_at", 1)])
    res = {}
    for co in db.payments.distinct("company_id"):
        q = {"company_id": co, **D.received_match(fr, t, {"$in": ["Cleared", "Reversed"]})}
        rows = list(db.payments.find(q, {"_id": 0, "id": 1, "payment_mode_code": 1, "amount_paise": 1}))
        modes, sums = [], {}
        for r in rows:
            m = r["payment_mode_code"]
            modes.append(m) if m not in modes else None
            sums[m] = sums.get(m, 0) + r.get("amount_paise", 0)
        ex = db.payments.find(q).explain()["queryPlanner"]["winningPlan"]
        res[co[:8]] = {"first_seen": modes, "sums": sums, "ids_order": [r["id"][:8] for r in rows],
                       "plan": json.dumps(ex)[:300]}
    out[X] = res
print(json.dumps(out, indent=1))
