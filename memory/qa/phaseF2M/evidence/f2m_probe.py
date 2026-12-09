"""F2M lab probe (read-only API calls): FIN-2 vs classic bank-receipts, window = 1st of month .. day, for each day.
python f2m_probe.py PORT FIRST_DAY LAST_DAY > out.jsonl"""

import json
import os
import sys
from datetime import date, timedelta

import requests

API = f"http://127.0.0.1:{sys.argv[1]}/api"
H = {"x-rate-limit-bypass": "kkt-test-bypass-local"}
tok = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}, headers=H).json()
H["Authorization"] = f"Bearer {tok['access_token']}"
d, end = date.fromisoformat(sys.argv[2]), date.fromisoformat(sys.argv[3])
while d <= end:
    fr, to = d.replace(day=1).isoformat(), d.isoformat()
    p = requests.post(f"{API}/powerful/fin/FIN-2", json={"filters": {"from_date": fr, "to_date": to}}, headers=H, timeout=120).json()
    c = requests.get(f"{API}/reports/bank-receipts", params={"from_date": fr, "to_date": to}, headers=H, timeout=120).json()["totals"]
    t = p["totals"]

    row = {
        "day": to, "from": fr,
        "fin2_in_hand": t["in_hand"], "fin2_in_hand_n": t["in_hand_n"],
        "classic_in_hand": c["in_hand_paise"], "classic_in_hand_n": c["in_hand_n"],
        "diff": c["in_hand_paise"] - t["in_hand"], "diff_n": c["in_hand_n"] - t["in_hand_n"],
        "collected_eq": t["collected"] == c["collections_paise"], "cash_eq": t["cash"] == c["cash_mode_paise"],
        "ties_ok": p.get("ties_ok"),
    }
    print(json.dumps(row), flush=True)
    d += timedelta(days=1)
