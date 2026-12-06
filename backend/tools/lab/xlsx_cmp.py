"""A2-r1: capture every Powerful Excel (FIN + CUS × admin / Account-only × filters), then prove only "Data" changed.
python -m tools.lab.xlsx_cmp capture DIR · python -m tools.lab.xlsx_cmp compare BEFORE AFTER"""

import json
import os
import sys

import requests
from openpyxl import load_workbook

API = os.environ.get("KKT_API", "http://localhost:8001/api")
USERS = ("admin@kkt.in", "accounts.ao@kkt.in")
CODES = [f"FIN-{i}" for i in range(1, 6)] + [f"CUS-{i}" for i in range(1, 6)]
FILTERS = [{}, {"from_date": "2026-04-01", "to_date": "2026-10-31"}]


def _tok(email):
    r = requests.post(f"{API}/auth/login", json={"email": email, "password": os.environ["DEMO_PASSWORD"]}, timeout=30)
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def capture(d):
    os.makedirs(d, exist_ok=True)
    for u in USERS:
        h = _tok(u)
        for code in CODES:
            sec = code[:3].lower()
            for i, f in enumerate(FILTERS):
                r = requests.post(
                    f"{API}/powerful/{sec}/{code}/export/xlsx", json={"filters": f}, headers=h, timeout=300
                )
                r.raise_for_status()
                with open(f"{d}/{u.split('@')[0]}_{code}_{i}.xlsx", "wb") as fh:
                    fh.write(r.content)
    print("captured", len(os.listdir(d)))


def _dump(path):
    wb = load_workbook(path)
    out = {}
    for ws in wb.worksheets:
        out[ws.title] = {
            "cells": [[(c.value, c.number_format) for c in row] for row in ws.iter_rows()],
            "merged": sorted(str(m) for m in ws.merged_cells.ranges),
            "freeze": ws.freeze_panes,
        }
    return out


def compare(a, b):
    diffs, files = 0, sorted(os.listdir(a))
    for name in files:
        x, y = _dump(f"{a}/{name}"), _dump(f"{b}/{name}")
        added = [s for s in y if s not in x]
        removed = [s for s in x if s not in y]
        if added != ["Data"] or removed:
            diffs += 1
            print("SHEETS", name, "added", added, "removed", removed)
        for s in x:
            if s in y and x[s] != y[s]:
                diffs += 1
                print("CHANGED", name, s)
    print(json.dumps({"files": len(files), "sheet_differences_outside_Data": diffs}))
    return diffs


if __name__ == "__main__":
    if sys.argv[1] == "capture":
        capture(sys.argv[2])
    else:
        sys.exit(1 if compare(sys.argv[2], sys.argv[3]) else 0)
