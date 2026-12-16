"""phase-oabk Q-1448 / Q-1449 / Q-1451 / JRN-866…872 on a scratch copy. The P5 Owner ("owner") and the Account-only
person ("accounts"), each on their own linked phone:
- kinds = the website's own gates (Powerful meta reports, the Universal meta, the history export right);
- every kind × format: the app's book vs the website's book for the same person and filters, text-extracted (PDF text
  per page, XLSX cell values per sheet; the build time stamp masked) → differences (Must 0);
- the P5 scan over the text of every Account-only book (Must 0);
- refusals: another phone, the other person's phone, another company, expired, not ready → 404 with no bytes (Must 0);
- one book at a time per phone (429 SLOW_DOWN + Retry-After); a locked company → 409 on every books route.
python tools/lab/oabk_lab.py --base http://127.0.0.1:8061 --db kkt_oabk_lab --out F.json [--kinds FIN-1,UNI-BOOK]"""

import argparse
import io
import json
import re
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_tieout as T
from oa2_common import V1, Lab

PERSONS = ["owner", "accounts"]
STAMP = re.compile(
    r"\b\d{1,2}[:.]\d{2}(:\d{2})?\s*(am|pm|AM|PM|IST)?\b|\b\d{4}-\d{2}-\d{2}T[\d:.+Z-]+"
)  # build time only


def text(data: bytes, fmt: str) -> list[str]:
    if fmt == "pdf":
        from pypdf import PdfReader

        return [STAMP.sub("<t>", p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages]
    from openpyxl import load_workbook

    wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    return [STAMP.sub("<t>", ws.title + "\n" + "\n".join("\t".join("" if c is None else str(c) for c in r)
                                                         for r in ws.iter_rows(values_only=True)))
            for ws in wb.worksheets]  # fmt: skip


def poll(L, path, tok, done=("done", "ready"), bad=("stopped", "failed")) -> dict:
    t0 = time.monotonic()
    while time.monotonic() - t0 < 900:
        st, js, r = L.call("GET", path, tok)
        if st == 429:  # the app's own behaviour: wait Retry-After
            time.sleep(int(r.headers.get("Retry-After") or 5) + 0.2)
            continue
        if st != 200 or js.get("status") in (*done, *bad):
            return {"http": st} | js
        time.sleep(2.0)
    return {"http": 0, "status": "timeout"}


class Run:
    def __init__(self, L: Lab, keys: dict):
        self.L, self.keys = L, keys
        self.R = {"books": 0, "differences": 0, "diff_samples": [], "page_mismatch": [], "p5_hits": [],
                  "refusals_with_data": 0, "refusals": [], "kinds": {}, "failed": [], "history_rows": {}}  # fmt: skip

    # ---------- the website's own book for this person ----------
    def web(self, who, code, fmt, fd) -> bytes | None:
        L, tok = self.L, self.L.tok[who]
        if code == "UNI-BOOK":
            _, js, _ = L.call("POST", "/api/universal/books", tok, {"filters": fd, "format": fmt})
            j = js if js.get("status") == "done" else poll(L, f"/api/universal/books/{js['id']}", tok)
            return (
                L.call("GET", f"/api/universal/books/{js['id']}/file", tok)[2].content
                if j.get("status") == "done"
                else None
            )
        if code == "HISTORY":
            from routers.owner_app_books import history_filters

            _, js, _ = L.call("POST", "/api/history/exports", tok, {"format": fmt, "filters": history_filters(fd)})
            j = poll(L, f"/api/history/exports/{js['id']}", tok)
            return (
                L.call("GET", f"/api/history/exports/{js['id']}/file", tok)[2].content
                if j.get("status") == "ready"
                else None
            )
        from routers.owner_app_books import section

        st, js, r = L.call("POST", f"/api/powerful/{section(code)}/{code}/export/{fmt}", tok, {"filters": fd})
        if st == 202:  # CUS-1's big statement book: the website's background job
            j = poll(L, f"/api/powerful/books/{js['id']}", tok)
            return (
                L.call("GET", f"/api/powerful/books/{js['id']}/file", tok)[2].content
                if j.get("status") == "done"
                else None
            )
        return r.content if st == 200 else None

    # ---------- the app's book ----------
    def app(self, key, code, fmt, fd) -> tuple[str, bytes | None]:
        while True:
            st, js, r = self.L.call("POST", f"{V1}/books", key, {"kind": code.lower(), "format": fmt, "filters": fd})
            if st != 429:
                break
            time.sleep(int(r.headers.get("Retry-After") or 5) + 0.2)
        assert st == 202, (code, fmt, st, js)
        j = poll(self.L, f"{V1}/books/{js['book_id']}", key)
        if j.get("status") != "ready":
            self.R["failed"].append([code, fmt, j])
            return js["book_id"], None
        while (r := self.L.call("GET", f"{V1}/books/{js['book_id']}/file", key)[2]).status_code == 429:
            time.sleep(int(r.headers.get("Retry-After") or 5) + 0.2)
        return js["book_id"], r.content if r.status_code == 200 else None

    def kinds(self, who) -> list[dict]:
        L, tok = self.L, self.L.tok[who]
        _, ks, _ = L.call("GET", f"{V1}/books/kinds", self.keys[who][0])
        got = {k["code"] for k in ks["kinds"]}
        want = {r["code"] for sec in L.call("GET", "/api/powerful/meta", tok)[1]["sections"] for r in sec["reports"]}
        if L.call("GET", "/api/universal/meta", tok)[0] == 200 and "reports.cash_vs_account.view" in self.perms(who):
            want.add("UNI-BOOK")
        if "admin.history.export" in self.perms(who):
            want.add("HISTORY")
        self.R["kinds"][who] = {"app": sorted(got), "website": sorted(want), "same": got == want,
                                "universal": "UNI-BOOK" in got, "cash_day": "CASH-DAY" in got}  # fmt: skip
        return ks["kinds"]

    def perms(self, who) -> set:
        return set(self.L.call("GET", "/api/auth/me", self.L.tok[who])[1].get("permissions") or [])

    def person(self, who, only, amounts):
        key = self.keys[who][0]
        for k in self.kinds(who):
            if only and k["code"] not in only:
                continue
            for fmt in k["formats"]:
                # HISTORY up to yesterday: today's rows include this lab's own exports, written between the two books
                fd = (
                    {"date_to": (datetime.now(UTC) - timedelta(days=1)).date().isoformat()}
                    if k["code"] == "HISTORY"
                    else {}
                )
                bid, mine = self.app(key, k["code"], fmt, fd)
                theirs = self.web(who, k["code"], fmt, fd)
                self.R["books"] += 1
                if mine is None or theirs is None:
                    self.R["failed"].append([who, k["code"], fmt, mine is None, theirs is None])
                    continue
                a, b = text(mine, fmt), text(theirs, fmt)
                if len(a) != len(b):
                    self.R["page_mismatch"].append([who, k["code"], fmt, len(a), len(b)])
                d = [i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y] + list(
                    range(min(len(a), len(b)), max(len(a), len(b)))
                )
                if d:
                    self.R["differences"] += len(d)
                    if len(self.R["diff_samples"]) < 10:
                        i = d[0]
                        self.R["diff_samples"].append(
                            [who, k["code"], fmt, i, (a + [""] * 9)[i][:300], (b + [""] * 9)[i][:300]]
                        )
                if who == "owner" and k["code"] == "FIN-1":  # the scan's control: the P5 Owner's book does show P5
                    self.R["p5_control_owner_fin1"] = len(T.scan(T.unflat("\n".join(a)), "FIN-1", None))
                if who == "accounts":  # Q-1449: the P5 word, or a P5 amount as printed, anywhere in the book
                    body = T.unflat("\n".join(a))
                    hits = T.scan(body, f"{k['code']}.{fmt}", None)
                    hits += [
                        f"amount {k['code']}.{fmt}: {x}"
                        for v in amounts
                        for x in rupees(v)
                        if len(x) >= 6 and x in body
                    ]
                    self.R["p5_hits"] += hits[:5]
                self.last = (who, bid)

    def refusals(self):
        L = self.L
        owner_key, other_phone, acc_key = self.keys["owner"][0], self.keys["owner"][1], self.keys["accounts"][0]
        bid, data = self.app(owner_key, "FIN-1", "pdf", {})
        assert data, "a ready book to refuse"

        def tryit(name, key, b=bid):
            for p in (f"{V1}/books/{b}", f"{V1}/books/{b}/file"):
                st, js, r = L.call("GET", p, key)
                leaked = st != 404 or len(r.content) > 200 or b"%PDF" in r.content
                self.R["refusals"].append([name, p.rsplit("/", 1)[-1], st, js.get("code"), len(r.content)])
                self.R["refusals_with_data"] += int(leaked)

        tryit("another phone of the same person", other_phone)
        tryit("the other person's phone", acc_key)
        tryit("unknown book", owner_key, "00000000-0000-0000-0000-000000000000")
        row = L.db.report_books.find_one({"id": bid})
        L.db.report_books.update_one({"id": bid}, {"$set": {"company_id": "another-company"}})
        tryit("another company", owner_key)
        L.db.report_books.update_one({"id": bid}, {"$set": {"company_id": row["company_id"],
                                                            "created_at_dt": datetime.now(UTC) - timedelta(hours=25)}})  # fmt: skip
        tryit("past 24 h", owner_key)
        L.db.report_books.update_one({"id": bid}, {"$set": {"created_at_dt": row["created_at_dt"]}})
        ok = L.call("GET", f"{V1}/books/{bid}/file", owner_key)[0]
        self.R["refusals"].append(["the same phone again (control)", "file", ok, None, None])
        # JRN-869: a second book while the first builds
        st1, j1, _ = L.call("POST", f"{V1}/books", owner_key, {"kind": "uni-book", "format": "pdf", "filters": {}})
        st2, j2, r2 = L.call("POST", f"{V1}/books", owner_key, {"kind": "fin-1", "format": "xlsx", "filters": {}})
        self.R["second_book"] = {
            "first": st1,
            "second": st2,
            "code": j2.get("code"),
            "retry_after": r2.headers.get("Retry-After"),
        }
        if st1 == 202:
            poll(L, f"{V1}/books/{j1['book_id']}", owner_key)
        st3, j3, _ = L.call("POST", f"{V1}/books", owner_key, {"kind": "fin-1", "format": "xlsx", "filters": {}})
        self.R["second_book"]["after_first_done"] = st3
        if st3 == 202:
            poll(L, f"{V1}/books/{j3['book_id']}", owner_key)

    def history_rows(self, since):
        q = {
            "company_id": self.L.home,
            "created_at": {"$gte": since},
            "action": {"$in": ["report.powerful.export", "history.export"]},
        }
        rows = list(self.L.db.audit_logs.find(q, {"_id": 0, "action": 1, "after.via": 1}))
        self.R["history_rows"] = {"app": sum(1 for r in rows if (r.get("after") or {}).get("via") == "owner app"),
                                  "website": sum(1 for r in rows if (r.get("after") or {}).get("via") != "owner app")}  # fmt: skip


def lock_check(L, key) -> dict:
    """JRN-871 (lab copy only): the Owner sets lock codes, the lock code at the staff sign-in locks the company → every
    books route 409; the unlock code → the routes work again."""
    import os

    lock, unlock = "482915", "7391046285"
    st, js, _ = L.call(
        "POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"}
    )
    assert st == 200, (st, js)
    tok = js["access_token"]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        st, js, _ = L.call("PUT", "/api/emergency-lock", tok, {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"],
                                                               "lock_code": lock, "unlock_code": unlock})  # fmt: skip
        assert st == 200, (st, js)
    st = L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": lock})[0]
    time.sleep(2)
    got = [L.call(m, f"{V1}{p}", key, b)[0] for m, p, b in (("GET", "/books/kinds", None), ("POST", "/books", {"kind": "fin-1", "format": "pdf"}),
                                                            ("GET", "/books/x", None), ("GET", "/books/x/file", None))]  # fmt: skip
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": unlock})
    time.sleep(2)
    return {"lock_answer": st, "locked": got, "after_unlock": L.call("GET", f"{V1}/books/kinds", key)[0]}


def rupees(paise: int) -> set[str]:
    """A P5 amount as a book prints it: ₹ with Indian grouping (and plain digits for the XLSX cells)."""
    r = paise // 100
    s, head = str(r), ""
    if len(s) > 3:
        head, s = s[:-3], s[-3:]
        head = ",".join([head[max(0, i - 2) : i] for i in range(len(head), 0, -2)][::-1])
    return {f"{head},{s}" if head else s, str(r)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--kinds", default="")
    ap.add_argument("--lock", action="store_true")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # before the app modules this lab imports (Lab binds it too)
    L = Lab(a.base, a.db)
    L.people(("owner", "accounts"))
    ids = [L.user(w)["id"] for w in PERSONS]
    L.db.owner_app_links.update_many({"user_id": {"$in": ids}, "status": {"$in": ["pending", "approved", "linked"]}},
                                     {"$set": {"status": "unlinked"}})  # fmt: skip
    keys = {w: [L.link(w, f"dev-oabk-{w}-{i}") for i in range(2)] for w in PERSONS}
    T.FLAT_WORDS.update(f["flat_number"] for f in L.db.flats.find({"company_id": L.home}, {"flat_number": 1})
                        if T.P5_WORD.fullmatch(f["flat_number"] or ""))  # fmt: skip
    w1 = L.web("owner", "FIN-1", {})
    amounts = frozenset(v for v in [w1["totals"].get("p5")] + [t.get("p5") for t in w1["towers"]]
                        if isinstance(v, int) and v > 100000)  # fmt: skip
    since = datetime.now(UTC).isoformat()
    run = Run(L, keys)
    only = set(a.kinds.split(",")) - {""}
    for w in PERSONS:
        run.person(w, only, amounts)
    run.history_rows(since)
    run.refusals()
    if a.lock:
        run.R["lock"] = lock_check(L, keys["owner"][0])
    R = run.R
    R["PASS"] = (R["differences"] == 0 and not R["page_mismatch"] and not R["p5_hits"] and R["refusals_with_data"] == 0
                 and R.get("p5_control_owner_fin1", 1) > 0 and not R["failed"] and all(v["same"] and not v["cash_day"] for v in R["kinds"].values())
                 and not R["kinds"]["accounts"]["universal"] and R["second_book"]["second"] == 429
                 and R["second_book"]["code"] == "SLOW_DOWN" and bool(R["second_book"]["retry_after"])
                 and (not a.lock or (set(R["lock"]["locked"]) == {409} and R["lock"]["after_unlock"] == 200)))  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: R[k] for k in ("PASS", "books", "differences", "refusals_with_data", "second_book")}
                     | {"p5_hits": len(R["p5_hits"]), "failed": len(R["failed"]), "page_mismatch": len(R["page_mismatch"]),
                        "history_rows": R["history_rows"], "lock": R.get("lock")}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
