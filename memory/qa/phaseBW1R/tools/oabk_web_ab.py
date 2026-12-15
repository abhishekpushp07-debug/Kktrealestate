"""phase-oabk: the website's own exports are unchanged by OA-BK's extraction (export_section → export_input /
export_bytes / export_name; start_export → export_data). Old tree (A) vs oabk (B), two servers on ONE lab copy (twin
copies differ in Mongo's natural order, which orders the website's tied rows, and in the data stamp in the book's
verify code), the same person and filters: every Powerful report × PDF/XLSX, the history export × PDF/XLSX and the
Universal book × PDF/XLSX → text-extracted equality (PDF per page, XLSX cell by cell), the same filename and the same
History rows. Must 0 differences.
python tools/lab/oabk_web_ab.py --a URL --db-a DB --b URL --db-b DB --out F.json"""

import argparse
import json
import re
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import Lab
from oabk_lab import poll, text

PERSONS = ["owner", "accounts"]
ACTIONS = ["report.powerful.export", "history.export"]
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def fname(r) -> str:
    return (re.search(r'filename="([^"]+)"', r.headers.get("content-disposition", "")) or [None, None])[1]


def export(L, who, kind, code, fmt) -> tuple[int, str | None, bytes]:
    tok = L.tok[who]
    if kind == "universal":  # BW1: one shared copy → the other tree's finished book would be a cache hit, not a build
        L.db.report_books.delete_many({"company_id": L.home, "key": {"$exists": True}, "status": "done"})
        st, js, _ = L.call("POST", "/api/universal/books", tok, {"filters": {}, "format": fmt})
        if st not in (200, 202):
            return st, None, b""
        j = js if js.get("status") == "done" else poll(L, f"/api/universal/books/{js['id']}", tok)
        r = L.call("GET", f"/api/universal/books/{js['id']}/file", tok)[2]
        return (r.status_code if j.get("status") == "done" else 0), fname(r), r.content
    if kind == "history":
        day = (datetime.now(UTC) - timedelta(days=1)).date().isoformat()
        st, js, _ = L.call("POST", "/api/history/exports", tok, {"format": fmt, "filters": {"date_to": day}})
        if st != 200:
            return st, None, b""
        poll(L, f"/api/history/exports/{js['id']}", tok)
        r = L.call("GET", f"/api/history/exports/{js['id']}/file", tok)[2]
        return r.status_code, fname(r), r.content
    st, js, r = L.call("POST", f"/api/powerful/{kind}/{code}/export/{fmt}", tok, {"filters": {}})
    if st == 202:
        poll(L, f"/api/powerful/books/{js['id']}", tok)
        r = L.call("GET", f"/api/powerful/books/{js['id']}/file", tok)[2]
        st = r.status_code
    return st, fname(r), r.content if st == 200 else b""


def rows(L, since) -> list:
    out = []
    for r in L.db.audit_logs.find({"company_id": L.home, "created_at": {"$gte": since}, "action": {"$in": ACTIONS}},
                                  {"_id": 0, "action": 1, "entity_type": 1, "entity_id": 1, "after": 1, "actor_id": 1}).sort("created_at", 1):  # fmt: skip
        out.append(UUID.sub("<id>", json.dumps(r, sort_keys=True, default=str)))
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("--a", "--db-a", "--b", "--db-b", "--out"):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    A, B = Lab(a.a, a.db_a), Lab(a.b, a.db_b)
    for L in (A, B):
        L.people(("owner", "accounts"))
    from routers import powerful as PW

    def section(code):  # = routers/owner_app_books.section (OA-BK, outside the chain)
        return next(k for k, _, rs in PW.SECTIONS for r in rs if r["code"] == code)

    from tools.owner_app_docs import registry

    jobs = [("universal", "UNI-BOOK"), ("history", "HISTORY")] + [
        (section(r["id"]), r["id"]) for r in registry() if r["id"] not in ("UNI-BOOK", "HISTORY", "CASH-DAY")
    ]
    R = {"exports": 0, "both_refused": 0, "differences": 0, "name_differences": 0, "status_differences": 0,
         "history_row_differences": 0, "samples": []}  # fmt: skip
    fresh = time.monotonic()
    for who in PERSONS:
        for kind, code in jobs:
            for fmt in ("pdf", "xlsx"):
                if time.monotonic() - fresh > 300:  # BW1: a 15-minute access token must not expire mid-run
                    for L in (A, B):
                        L.tok.update({w: L.login(w) for w in PERSONS})
                    fresh = time.monotonic()
                t0 = datetime.now(UTC).isoformat()
                sa, na, da = export(A, who, kind, code, fmt)
                ra, t1 = rows(A, t0), datetime.now(UTC).isoformat()  # one shared copy: each tree's rows by time
                sb, nb, db_ = export(B, who, kind, code, fmt)
                rb = rows(B, t1)
                R["exports"] += 1
                if ra != rb:
                    R["history_row_differences"] += 1
                    R["samples"].append([who, code, fmt, "history", ra[:2], rb[:2]])
                if sa != sb:
                    R["status_differences"] += 1
                    R["samples"].append([who, code, fmt, "status", sa, sb])
                    continue
                if sa != 200:
                    R["both_refused"] += 1  # the website refuses this person on both trees (e.g. no right)
                    continue
                if na != nb:
                    R["name_differences"] += 1
                    R["samples"].append([who, code, fmt, "name", na, nb])
                ta, tb = text(da, fmt), text(db_, fmt)
                if ta != tb:
                    sa2, _, da2 = export(A, who, kind, code, fmt)  # diagnosis only: does the SAME tree repeat itself?
                    ta2 = text(da2, fmt) if sa2 == 200 else None
                    R.setdefault("diagnosis", []).append({"job": [who, code, fmt], "same_tree_repeat_equal": ta2 == ta,
                        "equal_ignoring_row_order": sorted("\n".join(ta).split("\n")) == sorted("\n".join(tb).split("\n"))})  # fmt: skip
                    R["differences"] += 1
                    i = next((i for i, (x, y) in enumerate(zip(ta, tb, strict=False)) if x != y), min(len(ta), len(tb)))
                    R["samples"].append(
                        [who, code, fmt, "text", i, len(ta), len(tb), (ta + [""])[i][:200], (tb + [""])[i][:200]]
                    )
                time.sleep(0.5)  # the 120-a-minute report limit is per person, not per tree
    R["PASS"] = not (
        R["differences"] or R["name_differences"] or R["status_differences"] or R["history_row_differences"]
    )
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k != "samples"}))
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
