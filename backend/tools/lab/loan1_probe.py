"""LOAN1 probe (fresh copy only): a project loan with a 24-row schedule; while its schedule is regenerated again and again
(PUT /schedule, rows None = from the terms), GET /api/project-loans/{id} is read: an answer with fewer than 24 pending
rows = a reader saw the delete-then-insert gap. Read counts only. python tools/lab/loan1_probe.py --base URL --db DB --out F"""

import argparse
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka5a_lab import TODAY, setup


def rows_of(js) -> int:
    for k in ("schedule", "repayments", "rows"):
        if isinstance(js.get(k), list):
            return len(js[k])
    return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only
    L = setup(a)
    tok = L.tok["owner"]
    st, loan, _ = L.call("POST", "/api/project-loans", tok, {"bank": "LOAN1 Bank", "account_no": "LN0001", "sanction_amount": 2400000,
                                                              "sanction_date": TODAY, "interest_pa": 10, "tenure_months": 24})  # fmt: skip
    lid = loan["id"]
    L.call("PUT", f"/api/project-loans/{lid}/schedule", tok, {"rows": None})
    full = rows_of(L.call("GET", f"/api/project-loans/{lid}", tok)[1])
    stop, sets, seen = threading.Event(), [], []

    def writer():
        while not stop.is_set() and sets.count(200) < 200:  # 200 applied regenerations; a 429 waits and retries
            sets.append(L.call("PUT", f"/api/project-loans/{lid}/schedule", tok, {"rows": None})[0])
            if sets[-1] == 429:
                time.sleep(1)

    t = threading.Thread(target=writer)
    t.start()
    while t.is_alive():
        seen.append(rows_of(L.call("GET", f"/api/project-loans/{lid}", tok)[1]))
    ok, rl = sets.count(200), sets.count(429)
    out = {"create": st, "full_rows": full, "regenerations_ok": ok, "rate_limited": rl, "other": len(sets) - ok - rl,
           "reads": len(seen), "short_reads": sum(1 for n in seen if n < full), "empty_reads": seen.count(0)}  # fmt: skip
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
