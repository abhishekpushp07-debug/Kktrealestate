"""OABK-I1 lab (release 12.0.1) on one fresh copy, BEFORE (main, --base) and AFTER (oabki1, --after) servers on it.
double (Q-1590): 50 Idempotency-Keys x 5 sends each (1 + 1 sequential resend + 3 concurrent) on AFTER: extra books = 0,
  every send the first book_id, GET /books lists exactly this phone's books, 428 without a key, no key / other phone.
files (Q-1591): 5 kinds made through the app on BEFORE and AFTER (the same person, filters, day): file sha256 equal,
  Content-Disposition equal, AFTER exposes it."""

import argparse
import hashlib
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from oa2_common import V1, Lab
from oabk_lab import poll

KINDS = [("PRJ-1", "xlsx"), ("PRJ-1", "pdf"), ("FIN-1", "pdf"), ("CUS-1", "xlsx"), ("HISTORY", "xlsx")]


def post(L, base, key, body, idem):
    hdr = {"Idempotency-Key": idem} if idem else {}
    while True:
        r = L.s.post(base + V1 + "/books", json=body, headers={**hdr, "Authorization": "Bearer " + key}, timeout=300)
        if r.status_code != 429 or idem is None:
            return r
        time.sleep(int(r.headers.get("Retry-After") or 5) + 0.2)


def double(a, L, key, other) -> dict:
    body = {"kind": "prj-1", "format": "xlsx", "filters": {}}
    R = {"keys": 0, "sends": 0, "replays_marked": 0, "wrong_id": [], "statuses": {}}
    before = L.db.report_books.count_documents({"oa": True})
    r = post(L, a.after, key, body, None)
    R["no_key"] = [r.status_code, r.json().get("code")]
    made = []
    for i in range(50):
        k = f"oabki1-{uuid.uuid4().hex}"
        first = post(L, a.after, key, body, k)
        ids = [first.json().get("book_id")]
        rs = [first, post(L, a.after, key, body, k)]
        with ThreadPoolExecutor(3) as ex:
            rs += list(ex.map(lambda _: post(L, a.after, key, body, k), range(3)))
        for x in rs:
            R["statuses"][str(x.status_code)] = R["statuses"].get(str(x.status_code), 0) + 1
            R["replays_marked"] += x.headers.get("Idempotent-Replay") == "true"
            if x.json().get("book_id") != ids[0]:
                R["wrong_id"].append([i, x.status_code, x.text[:120]])
        R["keys"], R["sends"] = R["keys"] + 1, R["sends"] + len(rs)
        made.append(ids[0])
        poll(L, f"{V1}/books/{ids[0]}", key)  # one book at a time per phone: let it finish before the next key
        if i == 0:
            other_try = post(L, a.after, other, body, k)  # the same key on another phone is a new action there
            R["other_phone_same_key"] = [other_try.status_code, other_try.json().get("book_id") not in (None, ids[0])]
            if other_try.status_code == 202:
                poll(L, f"{V1}/books/{other_try.json()['book_id']}", other)
                made_other = other_try.json()["book_id"]
    R["extra_books"] = L.db.report_books.count_documents({"oa": True}) - before - 50 - 1
    st, js, _ = L.call("GET", f"{V1}/books", key)
    listed = [b["id"] for b in js.get("books", [])]
    R["list"] = {"status": st, "n": len(listed), "all_mine": set(listed) == set(made), "recent_first": listed == made[::-1],
                 "other_phone_book_absent": made_other not in listed, "same_fields": sorted(js["books"][0]) == sorted(
                     L.call("GET", f"{V1}/books/{listed[0]}", key)[1])}  # fmt: skip
    R["PASS"] = (R["extra_books"] == 0 and not R["wrong_id"] and R["no_key"][0] == 428 and R["replays_marked"] == 200
                 and all(v is True for v in R["list"].values() if isinstance(v, bool)) and R["list"]["n"] == 50)  # fmt: skip
    return R


def make(L, base, key, code, fmt, idem):
    r = post(L, base, key, {"kind": code.lower(), "format": fmt, "filters": {}}, idem)
    assert r.status_code == 202, (base, code, fmt, r.status_code, r.text[:200])
    bid = r.json()["book_id"]
    j = poll_at(L, base, bid, key)
    f = L.s.get(f"{base}{V1}/books/{bid}/file", headers={"Authorization": "Bearer " + key}, timeout=300)
    return {"status": j.get("status"), "http": f.status_code, "sha256": hashlib.sha256(f.content).hexdigest(),
            "bytes": len(f.content), "disposition": f.headers.get("content-disposition"),
            "expose": f.headers.get("access-control-expose-headers")}  # fmt: skip


def poll_at(L, base, bid, key):
    for _ in range(450):
        r = L.s.get(f"{base}{V1}/books/{bid}", headers={"Authorization": "Bearer " + key}, timeout=60)
        if r.status_code == 200 and r.json().get("status") in ("ready", "failed"):
            return r.json()
        time.sleep(2)
    return {"status": "timeout"}


def files(a, L, key) -> dict:
    R = {"kinds": [], "differences": []}
    for code, fmt in KINDS:
        b = make(
            L, a.base, key, code, fmt, None
        )  # BEFORE: main, no key (as the app sent it then; the key is ignored there)
        f = make(L, a.after, key, code, fmt, f"oabki1-files-{uuid.uuid4().hex}")
        same = (
            b["sha256"] == f["sha256"]
            and b["disposition"] == f["disposition"]
            and b["status"] == f["status"] == "ready"
        )
        R["kinds"].append({"kind": code, "format": fmt, "before": b, "after": f, "equal": same})
        if not same:
            R["differences"].append([code, fmt])
    R["expose_after"] = all(k["after"]["expose"] == "Content-Disposition" for k in R["kinds"])
    R["PASS"] = not R["differences"] and R["expose_after"]
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("double", "files"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--after", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "accounts"))
    L.db.owner_app_links.update_many({"device_name": {"$regex": "^dev-oabki1-"}}, {"$set": {"status": "unlinked"}})
    key, other = (
        L.link("owner", f"dev-oabki1-{uuid.uuid4().hex[:6]}"),
        L.link("owner", f"dev-oabki1-{uuid.uuid4().hex[:6]}"),
    )
    R = double(a, L, key, other) if a.part == "double" else files(a, L, key)
    json.dump(R, open(a.out, "w"), indent=1, default=str)
    print(json.dumps({"part": a.part, "PASS": R["PASS"]}))


if __name__ == "__main__":
    main()
