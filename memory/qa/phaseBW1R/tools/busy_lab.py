"""BW1R busy proof: the one export worker held by a Universal PDF book; 20 parallel Powerful exports → 202/200, Must 0 × 504."""

import argparse
import json
import sys
import threading
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import Lab
from oabk_lab import poll

CODES = ["SAL-1", "FIN-1", "PRJ-1", "INV-1", "CUS-1"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = Lab(a.url, a.db)
    L.people(("owner",))
    tok = L.tok["owner"]
    from routers import powerful as PW

    sec = {r["code"]: k for k, _, rs in PW.SECTIONS for r in rs}
    R = {"rounds": 0, "status": Counter(), "files_ok": 0, "jobs": 0}
    for _ in range(3):
        L.db.report_books.delete_many({"company_id": L.home, "key": {"$exists": True}, "status": "done"})
        st, js, _ = L.call("POST", "/api/universal/books", tok, {"filters": {}, "format": "pdf"})
        res = []

        def one(code, fmt):
            s, j, _ = L.call("POST", f"/api/powerful/{sec[code]}/{code}/export/{fmt}", tok, {"filters": {}})
            res.append((s, j))

        th = [threading.Thread(target=one, args=(CODES[i % 5], "xlsx" if i % 2 else "pdf")) for i in range(20)]
        for t in th:
            t.start()
        for t in th:
            t.join()
        for s, j in res:
            R["status"][s] += 1
            if s == 202:
                R["jobs"] += 1
                d = poll(L, f"/api/powerful/books/{j['id']}", tok)
                f = L.call("GET", f"/api/powerful/books/{j['id']}/file", tok)[2]
                R["files_ok"] += d.get("status") == "done" and f.status_code == 200 and len(f.content) > 0
        if st == 202:
            poll(L, f"/api/universal/books/{js['id']}", tok)
        R["rounds"] += 1
    R["status"] = dict(R["status"])
    R["PASS"] = R["status"].get(504, 0) == 0 and R["status"].get(500, 0) == 0 and R["files_ok"] == R["jobs"] > 0
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps(R))


if __name__ == "__main__":
    main()
