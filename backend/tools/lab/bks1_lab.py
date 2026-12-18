"""BKS1 lab (12.0.4) on one fresh copy: list order never depends on the page size or the cursor, test-lineage rows come
last in the whole walk, and the owner-app lists equal the website's whole walk. Lists: bookings, customers, leads, refunds
(each with its default sort, sent and not sent)."""

import argparse
import json
import uuid

from oa2_common import V1, Lab, wait

LISTS = {"/api/bookings": ("-booking_date", ("customer_name", "booking_number"), f"{V1}/sales/bookings"),
         "/api/customers": ("-created_at", ("full_name", "customer_code"), None),
         "/api/leads": ("-created_at", (), None), "/api/refunds": ("-created_at", (), None),
         "/api/service-requests": ("-created_at", (), None)}  # fmt: skip


def get(L, path, tok, params):
    while True:
        st, js, r = L.call("GET", path, tok, None, params=params)
        if not wait(r):
            assert st == 200, (path, params, st, str(js)[:200])
            return js


def pages(L, path, tok, base, size) -> list:
    out, p = [], 1
    while True:
        js = get(L, path, tok, base | {"page": p, "page_size": size})
        out += [i["id"] for i in js["items"]]
        if len(js["items"]) < size or len(out) >= js.get("total", 10**9):
            return out
        p += 1


def walk(L, path, tok, base, limit, first_page=False) -> list:
    out, cur = [], None
    if first_page:  # page mode's next_cursor hands off to cursor mode
        js = get(L, path, tok, base | {"page": 1, "page_size": limit})
        out, cur = [i["id"] for i in js["items"]], js.get("next_cursor")
        if not cur:
            return out
    while True:
        q = base | {"limit": limit} | ({"cursor": cur} if cur else {})
        js = get(L, path, tok, q)
        out += [i["id"] for i in js["items"]]
        while js.get("next_part"):  # owner-app full view: one page in ≤ 60 KB parts
            js = get(L, path, tok, q | {"part": js["next_part"]})
            out += [i["id"] for i in js["items"]]
        cur = js.get("next_cursor")
        if not cur:
            return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    from services.hard_purge import is_test

    L = Lab(a.base, a.db)

    L.people(("owner",))
    key = L.link("owner", f"dev-bks1-{uuid.uuid4().hex[:6]}")
    tok, R = L.tok["owner"], {"lists": {}}
    for path, (default, fields, app) in LISTS.items():
        for label, base in (("sort sent", {"sort": default}), ("no sort", {})):
            whole = pages(L, path, tok, base, 100)
            r = {"rows": len(whole), "unique": len(set(whole)) == len(whole)}
            r["page_sizes_equal"] = {str(n): pages(L, path, tok, base, n) == whole for n in (5, 10, 24)}
            r["cursor_equal"] = walk(L, path, tok, base, 7) == whole
            r["page_to_cursor_equal"] = walk(L, path, tok, base, 5, first_page=True) == whole
            if fields:
                docs = {d["id"]: d for d in L.db[path.split("/")[-1]].find({"id": {"$in": whole}}, {"_id": 0})}
                flags = [is_test(*(docs[i].get(f) for f in fields)) for i in whole]
                r["test_rows"], r["tests_last"] = sum(flags), flags == sorted(flags)
            if app and label == "sort sent":
                r["app_cursor_equal"] = walk(L, app, key, {"sort": default}, 9) == whole
                r["app_compact_equal"] = walk(L, app, key, {"sort": default, "view": "compact"}, 9) == whole
            R["lists"][f"{path} ({label})"] = r
    R["PASS"] = all(r["unique"] and all(r["page_sizes_equal"].values()) and r["cursor_equal"] and r["page_to_cursor_equal"] and r.get("tests_last", True)
                    and r.get("app_cursor_equal", True) and r.get("app_compact_equal", True) for r in R["lists"].values())  # fmt: skip
    json.dump(R, open(a.out, "w"), indent=1)
    print(json.dumps({"PASS": R["PASS"]}))


if __name__ == "__main__":
    main()
