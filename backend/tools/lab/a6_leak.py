"""A6 Q-162: P5 or deal-derived values, counts or labels in SAL-1…5 JSON, PDF and Excel for no-P5 users."""

import io
import os
import re
import sys

import requests
from openpyxl import load_workbook

API = sys.argv[1].rstrip("/") + "/api"
WORDS = re.compile(r"\bP5\b|\bcash\b|\bdeal\b|List value|list_value|Discount|discount|Average rate|avg_rate", re.I)
leaks = 0


def tok(email):
    r = requests.post(
        f"{API}/auth/login", json={"email": email, "password": os.environ["DEMO_PASSWORD"]}, timeout=30
    ).json()
    return {"Authorization": f"Bearer {r['access_token']}"}


adm = tok("admin@kkt.in")
for email in ("accounts.ao@kkt.in", "tscheck.nop5@kkt.in"):
    h = tok(email)
    for code in ("SAL-1", "SAL-2", "SAL-3", "SAL-4", "SAL-5"):
        r = requests.post(f"{API}/powerful/sal/{code}", json={"filters": {}}, headers=h, timeout=120)
        if r.status_code != 200:
            print(email, code, r.status_code)
            continue
        js = r.text
        full = requests.post(f"{API}/powerful/sal/{code}", json={"filters": {}}, headers=adm, timeout=120).json()
        p5_figs = {
            str(full["totals"][k]) for k in ("list_value", "discount", "avg_rate", "list") if k in full["totals"]
        }
        p5_figs |= {str(full["totals"][k]) for k in ("booked", "value", "received", "avg_ticket") if k in full["totals"]
                    and full["totals"][k] != r.json()["totals"].get(k)}  # fmt: skip
        words = len(
            WORDS.findall(js.replace("Discounts & Price Changes", "").replace("How have our prices changed?", ""))
        )
        figs = sum(1 for v in p5_figs if v not in ("0", "None") and re.search(rf"\b{re.escape(v)}\b", js))
        x = requests.post(f"{API}/powerful/sal/{code}/export/xlsx", json={"filters": {}}, headers=h, timeout=120)
        wb = load_workbook(io.BytesIO(x.content))
        xt = " ".join(str(c.value) for ws in wb for row in ws.iter_rows() for c in row if c.value is not None)
        xw = len(WORDS.findall(xt.replace("Discounts & Price Changes", "").replace("How have our prices changed?", "")))
        p = requests.post(f"{API}/powerful/sal/{code}/export/pdf", json={"filters": {}}, headers=h, timeout=120)
        pw = len(re.findall(rb"\(P5\)|\(cash\)|List value|Average rate", p.content))
        leaks += words + figs + xw + pw
        print(email, code, "JSON words", words, "P5 figures", figs, "Excel words", xw, "PDF words", pw)
print("Q-162 leaks:", leaks)
sys.exit(1 if leaks else 0)
