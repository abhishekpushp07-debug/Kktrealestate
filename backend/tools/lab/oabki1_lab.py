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
from datetime import UTC, datetime, timedelta

from oa2_common import V1, Lab
from oabk_lab import text

YESTERDAY = (datetime.now(UTC) - timedelta(days=1)).date().isoformat()  # HISTORY: without the lab's own export rows
KINDS = [
    ("PRJ-1", "xlsx", {}),
    ("PRJ-1", "pdf", {}),
    ("FIN-1", "pdf", {}),
    ("CUS-1", "xlsx", {}),
    ("HISTORY", "xlsx", {"date_to": YESTERDAY}),
]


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
            rs += list(ex.map(lambda _, k=k: post(L, a.after, key, body, k), range(3)))
        for x in rs:
            R["statuses"][str(x.status_code)] = R["statuses"].get(str(x.status_code), 0) + 1
            R["replays_marked"] += x.headers.get("Idempotent-Replay") == "true"
            if x.json().get("book_id") != ids[0]:
                R["wrong_id"].append([i, x.status_code, x.text[:120]])
        R["keys"], R["sends"] = R["keys"] + 1, R["sends"] + len(rs)
        made.append(ids[0])
        poll_at(L, a.after, ids[0], key)  # one book at a time per phone: let it finish before the next key
        if i == 0:
            other_try = post(L, a.after, other, body, k)  # the same key on another phone is a new action there
            R["other_phone_same_key"] = [other_try.status_code, other_try.json().get("book_id") not in (None, ids[0])]
            if other_try.status_code == 202:
                poll_at(L, a.after, other_try.json()["book_id"], other)
                made_other = other_try.json()["book_id"]
    R["extra_books"] = L.db.report_books.count_documents({"oa": True}) - before - 50 - 1
    js = L.s.get(f"{a.after}{V1}/books", headers={"Authorization": "Bearer " + key}, timeout=60).json()
    one = L.s.get(f"{a.after}{V1}/books/{made[-1]}", headers={"Authorization": "Bearer " + key}, timeout=60).json()
    listed = [b["id"] for b in js.get("books", [])]
    R["list"] = {
        "n": len(listed),
        "all_mine": set(listed) == set(made),
        "recent_first": listed == made[::-1],
        "other_phone_book_absent": made_other not in listed,
        "same_fields": js["books"][0] == one,
    }
    R["PASS"] = (R["extra_books"] == 0 and not R["wrong_id"] and R["no_key"][0] == 428 and R["replays_marked"] == 200
                 and all(v is True for v in R["list"].values() if isinstance(v, bool)) and R["list"]["n"] == 50)  # fmt: skip
    return R


def make(L, base, key, code, fmt, fd, idem):
    r = post(L, base, key, {"kind": code.lower(), "format": fmt, "filters": fd}, idem)
    assert r.status_code == 202, (base, code, fmt, r.status_code, r.text[:200])
    bid = r.json()["book_id"]
    j = poll_at(L, base, bid, key)
    f = L.s.get(f"{base}{V1}/books/{bid}/file", headers={"Authorization": "Bearer " + key}, timeout=300)
    body = "\f".join(text(f.content, fmt)) if f.status_code == 200 else ""
    return {"status": j.get("status"), "http": f.status_code, "sha256": hashlib.sha256(f.content).hexdigest(),
            "text_sha256": hashlib.sha256(body.encode()).hexdigest(), "text_chars": len(body),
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
    """Book files are not byte-stable (the pdf / xlsx build stamps): the file text with the time stamps masked (the OA-BK
    lab's text()) is compared, with a same-tree control showing the raw bytes move on their own."""
    R = {"kinds": [], "differences": []}
    c1, c2 = (make(L, a.base, key, "PRJ-1", "xlsx", {}, None) for _ in range(2))
    R["control_same_tree"] = {
        "raw_sha_equal": c1["sha256"] == c2["sha256"],
        "text_sha_equal": c1["text_sha256"] == c2["text_sha256"],
    }
    for code, fmt, fd in KINDS:
        b = make(L, a.base, key, code, fmt, fd, None)  # BEFORE: main (it ignored a key)
        f = make(L, a.after, key, code, fmt, fd, f"oabki1-files-{uuid.uuid4().hex}")
        same = (
            b["text_sha256"] == f["text_sha256"]
            and b["disposition"] == f["disposition"]
            and b["status"] == f["status"] == "ready"
        )
        R["kinds"].append({"kind": code, "format": fmt, "filters": fd, "before": b, "after": f, "equal": same})
        if not same:
            R["differences"].append([code, fmt])
    R["expose_after"] = all(k["after"]["expose"] == "Content-Disposition" for k in R["kinds"])
    R["expose_before"] = [k["before"]["expose"] for k in R["kinds"]]
    R["PASS"] = not R["differences"] and R["expose_after"] and R["control_same_tree"]["text_sha_equal"]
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
