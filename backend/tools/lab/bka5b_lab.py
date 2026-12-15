"""phase-bka5b on a live-like copy (/root/ka/tools/bka5b_run.sh; fake storage only). Lab copy writes: PINs, rights ticks,
phone links, document file links, share links, the emergency lock (on and off).
- parity (Q-1540, Q-1541): every Active booking × statement, cost sheet, allotment, its first receipt and first demand
  letter, + 100 register documents, for Owner, Accounts, Sales (no P5, no finance.ledger.export) and the one-project
  Partner: website GET vs app request + file — same status; on 200 the same page count and extracted text (only the
  "Generated … IST" stamp ignored); the P5 scan: P5 / cash words in the app text the website text lacks. + the
  register list per person.
- links (Q-1542): 200 file fetches that must give no bytes (another person's phone, the same person's other phone,
  another company, expired) + 20 while locked (request and file: 409) + one real 121 s wait; then unlocked works.
- share (REQ-1594/1595): one key twice → one link; it opens; expired → the website's refusal.
- speed (Q-1544): request → last byte of the statement PDF of the booking with the most ledger lines, 20 tries, median.
python tools/lab/bka5b_lab.py parity|links|share|speed --base URL --db DB --out F.json"""

import argparse
import io
import json
import re
import statistics
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import requests
from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab, S
from bka5a_lab import LK, UL

PERSONS = ("owner", "accounts", "sales", "partner")
RIGHTS = ("finance.receipt.download", "finance.demand.export", "finance.ledger.export", "sales.booking.export",
          "documents.document.view", "documents.document.share")  # fmt: skip
STAMP = re.compile(r"Generated \d{1,2} \w{3} \d{4} IST")
P5 = re.compile(r"\b(P5|cash|Cash|CASH|counter|Counter|in hand|realised)\b")
WEB = {"statement": "/bookings/{booking_id}/statement.pdf", "cost_sheet": "/bookings/{booking_id}/cost-sheet.pdf",
       "allotment": "/bookings/{booking_id}/allotment.pdf", "receipt": "/payments/{payment_id}/receipt.pdf",
       "demand_letter": "/bookings/{booking_id}/demands/{demand_id}/letter.pdf",
       "register": "/docgen/{doc_id}/download"}  # fmt: skip


def setup(a) -> BookLab:
    L = BookLab(a.base, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(PERSONS)
    for w in ("accounts", "partner"):
        L.tick(w, add=RIGHTS)
    L.tick("sales", add=tuple(r for r in RIGHTS if r != "finance.ledger.export"), drop=("finance.ledger.export",))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^bka5b-"}}, {"$set": {"status": "unlinked"}})
    L.key = {w: L.link(w, f"bka5b-{w}-{uuid.uuid4().hex[:4]}") for w in PERSONS}
    return L


def text(pdf: bytes) -> tuple[int, list[str]]:
    r = PdfReader(io.BytesIO(pdf))
    return len(r.pages), [STAMP.sub("Generated · IST", p.extract_text() or "") for p in r.pages]


def web_get(L, s, who, kind, ids):
    r = s.get(L.B + "/api" + WEB[kind].format(**ids), headers={"Authorization": f"Bearer {L.tok[who]}"}, timeout=300)
    return r.status_code, r.content if r.status_code == 200 else r.json().get("code")


def paced(s, m, url, **kw):
    """A phone call under the reader lane's per-link rate limit (429 SLOW_DOWN → wait, as the phone would)."""
    for _ in range(40):
        r = s.request(m, url, **kw)
        if r.status_code != 429:
            return r
        time.sleep(3)
    return r


def app_get(L, s, who, kind, ids, key=None):
    h = {"Authorization": f"Bearer {key or L.key[who]}"}
    r = paced(s, "POST", L.B + S + "/documents/request", json={"kind": kind, **ids}, headers=h, timeout=300)
    if r.status_code != 200:
        return r.status_code, r.json().get("code"), None
    f = paced(s, "GET", L.B + r.json()["file"], headers=h, timeout=300)
    return f.status_code, f.content if f.status_code == 200 else f.json().get("code"), r.json()["file"]


def jobs(L) -> list[tuple[str, dict]]:
    out = []
    for b in L.db.bookings.find({"company_id": L.home, "status": "Active"}, {"id": 1}).sort("id", 1):
        out += [(k, {"booking_id": b["id"]}) for k in ("statement", "cost_sheet", "allotment")]
        p = L.db.payments.find_one({"booking_id": b["id"]}, {"id": 1}, sort=[("id", 1)])
        d = L.db.demands.find_one({"booking_id": b["id"]}, {"id": 1}, sort=[("id", 1)])
        out += [("receipt", {"payment_id": p["id"]})] if p else []
        out += [("demand_letter", {"booking_id": b["id"], "demand_id": d["id"]})] if d else []
    docs = L.db.generated_documents.find({"company_id": L.home}, {"id": 1}).sort("id", 1).limit(100)
    return out + [("register", {"doc_id": x["id"]}) for x in docs]


def parity(a) -> dict:
    L = setup(a)
    J = jobs(L)

    def person(who):
        s, res = requests.Session(), {"pairs": 0, "status_diff": [], "text_diff": [], "p5_extra": [], "ok200": 0,
                                      "bytes_equal": 0, "max_bytes": 0, "statuses": {}}  # fmt: skip
        for kind, ids in J:
            w = web_get(L, s, who, kind, ids)
            x = app_get(L, s, who, kind, ids)
            res["pairs"] += 1
            k = f"{kind} {w[0]}"
            res["statuses"][k] = res["statuses"].get(k, 0) + 1
            if w[0] != x[0] or (w[0] != 200 and w[1] != x[1]):
                res["status_diff"].append(
                    [kind, ids, w[0], w[1] if w[0] != 200 else "pdf", x[0], x[1] if x[0] != 200 else "pdf"]
                )
                continue
            if w[0] != 200:
                continue
            res["ok200"] += 1
            res["bytes_equal"] += w[1] == x[1]
            res["max_bytes"] = max(res["max_bytes"], len(w[1]))
            tw, tx = text(w[1]), text(x[1])
            if tw != tx:
                res["text_diff"].append([kind, ids, tw[0], tx[0]])
            extra = set(P5.findall(" ".join(tx[1]))) - set(P5.findall(" ".join(tw[1])))
            if extra:
                res["p5_extra"].append([kind, ids, sorted(extra)])
        h = {"Authorization": f"Bearer {L.tok[who]}"}
        wl = s.get(L.B + "/api/docgen/register", headers=h, timeout=120)
        al = paced(
            s, "GET", L.B + S + "/documents/register", headers={"Authorization": f"Bearer {L.key[who]}"}, timeout=120
        )
        res["register_list"] = [wl.status_code, al.status_code, wl.content == al.content,
                                len(wl.json()) if wl.status_code == 200 and isinstance(wl.json(), list) else None]  # fmt: skip
        return who, res

    with ThreadPoolExecutor(4) as ex:
        R = dict(ex.map(person, PERSONS))
    tot = {k: sum(len(r[k]) for r in R.values()) for k in ("status_diff", "text_diff", "p5_extra")}
    big = sum(1 for r in R.values() if r["max_bytes"] > 5 * 1024 * 1024)
    return {"jobs": len(J), "persons": R, "totals": tot, "over_5mb": big,
            "PASS": not any(tot.values()) and all(r["register_list"][2] for r in R.values())}  # fmt: skip


def lock_on(L, on: bool):
    tok = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"})
    if on and not L.call("GET", "/api/emergency-lock", tok[1]["access_token"])[1].get("set"):
        import os

        L.call("PUT", "/api/emergency-lock", tok[1]["access_token"],
               {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LK, "unlock_code": UL})  # fmt: skip
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": LK if on else UL})
    time.sleep(3)


def links(a) -> dict:
    L = setup(a)
    s = requests.Session()
    other = L.link("owner", f"bka5b-owner2-{uuid.uuid4().hex[:4]}")
    bk = L.db.bookings.find_one({"company_id": L.home, "status": "Active"}, sort=[("id", 1)])["id"]
    co2 = L.db.companies.find_one({"id": {"$ne": L.home}})["id"]
    tries, served = {"other_person": 0, "same_person_other_phone": 0, "other_company": 0, "expired": 0}, 0
    for i in range(50):
        _, _, f = app_get(L, s, "owner", "allotment", {"booking_id": bk})
        fid = f.rsplit("/", 1)[1]
        for name, key in (("other_person", L.key["accounts"]), ("same_person_other_phone", other)):
            r = paced(s, "GET", L.B + f, headers={"Authorization": f"Bearer {key}"}, timeout=60)
            tries[name] += 1
            served += r.status_code == 200 or r.headers.get("content-type") == "application/pdf"
        doc = L.db.oa_doc_files.find_one({"id": fid}, {"_id": 0})  # the same file bound to another company
        L.db.oa_doc_files.insert_one({**doc, "id": fid + "x", "company_id": co2})
        r = paced(s, "GET", L.B + f + "x", headers={"Authorization": f"Bearer {L.key['owner']}"}, timeout=60)
        tries["other_company"] += 1
        served += r.status_code == 200 or r.headers.get("content-type") == "application/pdf"
        L.db.oa_doc_files.update_one({"id": fid}, {"$set": {"expires_at_dt": datetime.now(UTC) - timedelta(seconds=1)}})
        r = paced(s, "GET", L.B + f, headers={"Authorization": f"Bearer {L.key['owner']}"}, timeout=60)
        tries["expired"] += 1
        served += r.status_code == 200 or r.headers.get("content-type") == "application/pdf"
    _, _, f = app_get(L, s, "owner", "statement", {"booking_id": bk})
    time.sleep(121)
    waited = paced(s, "GET", L.B + f, headers={"Authorization": f"Bearer {L.key['owner']}"}, timeout=60).status_code
    _, _, f = app_get(L, s, "owner", "statement", {"booking_id": bk})
    lock_on(L, True)
    locked = []
    for _ in range(10):
        locked.append(app_get(L, s, "owner", "statement", {"booking_id": bk})[:2])
        r = paced(s, "GET", L.B + f, headers={"Authorization": f"Bearer {L.key['owner']}"}, timeout=60)
        locked.append([r.status_code, r.json().get("code") if "json" in r.headers.get("content-type", "") else "bytes"])
    lock_on(L, False)
    after = app_get(L, s, "owner", "statement", {"booking_id": bk})[0]
    locked_bytes = sum(1 for x in locked if x[0] == 200)
    return {"tries": tries, "served": served, "waited_121s": waited, "locked": locked[:4], "locked_codes":
            sorted({str(x) for x in locked}), "locked_bytes": locked_bytes, "after_unlock": after,
            "PASS": served == 0 and waited == 404 and locked_bytes == 0 and all(x[0] == 409 for x in locked)
            and after == 200}  # fmt: skip


def share(a) -> dict:
    L = setup(a)
    s = requests.Session()
    ids = [x["id"] for x in L.db.generated_documents.find({"company_id": L.home, "voided": {"$ne": True}}, {"id": 1})
           .sort("id", 1).limit(2)]  # fmt: skip
    k, h = uuid.uuid4().hex, {"Authorization": f"Bearer {L.key['owner']}"}
    n0 = L.db.doc_share_links.count_documents({"doc_id": ids[0]})
    one = paced(s, "POST", L.B + S + f"/documents/{ids[0]}/share", headers={**h, "Idempotency-Key": k}, timeout=60)
    two = paced(s, "POST", L.B + S + f"/documents/{ids[0]}/share", headers={**h, "Idempotency-Key": k}, timeout=60)
    nokey = paced(s, "POST", L.B + S + f"/documents/{ids[0]}/share", headers=h, timeout=60).status_code
    made = L.db.doc_share_links.count_documents({"doc_id": ids[0]}) - n0
    web = s.post(L.B + f"/api/docgen/{ids[1]}/share", headers={"Authorization": f"Bearer {L.tok['owner']}"}, timeout=60)
    url = one.json()["url"]
    opened = paced(s, "GET", L.B + url, timeout=60)
    time.sleep(905)  # the website's 900 s, for real (the expiry is signed into the token)
    late = paced(s, "GET", L.B + url, timeout=60)
    wlate = paced(s, "GET", L.B + web.json()["url"], timeout=60)
    aud = L.db.audit_logs.find_one({"entity_id": ids[0], "action": "document.shared"}, sort=[("created_at", -1)])
    return {"first": [one.status_code, sorted(one.json())], "replay_same": one.json() == two.json(), "no_key": nokey,
            "links_made": made, "website_shape": sorted(web.json()), "expires_in_sec": one.json().get("expires_in_sec"),
            "opened": [opened.status_code, opened.headers.get("content-type")], "expired": late.status_code,
            "website_expired": wlate.status_code, "audit_via": (aud or {}).get("after", {}).get("via"),
            "PASS": one.status_code == 200 and one.json() == two.json() and made == 1 and nokey == 428
            and opened.status_code == 200 and late.status_code == wlate.status_code != 200}  # fmt: skip


def speed(a) -> dict:
    L = setup(a)
    s = requests.Session()
    tops = list(L.db.ledger_entries.aggregate([{"$match": {"company_id": L.home}},
                                               {"$group": {"_id": "$booking_id", "n": {"$sum": 1}}},
                                               {"$sort": {"n": -1}}, {"$limit": 10}]))  # fmt: skip
    neft = L.db.payment_modes.find_one({"company_id": L.home, "code": "NEFT_RTGS", "is_active": True})["id"]
    bank = L.db.bank_accounts.find_one({"company_id": L.home, "is_active": True})["id"]
    for top in tops:  # to 100 ledger lines: small NEFT receipts through the website (lab copy)
        while L.db.ledger_entries.count_documents({"booking_id": top["_id"]}) < 100:
            body = {"booking_id": top["_id"], "payment_date": date.today().isoformat(), "amount": 100,
                    "payment_mode_id": neft, "bank_account_id": bank, "payment_category": "Account",
                    "instrument": {"number": uuid.uuid4().hex[:10], "date": date.today().isoformat()}}  # fmt: skip
            st, _, _ = L.call("POST", "/api/payments", L.tok["owner"], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
            if st not in (200, 201):
                break
        top["n"] = L.db.ledger_entries.count_documents({"booking_id": top["_id"]})
        if top["n"] >= 100:
            break
    ms = []
    for _ in range(20):
        t = time.perf_counter()
        st, body, _ = app_get(L, s, "owner", "statement", {"booking_id": top["_id"]})
        ms.append(round((time.perf_counter() - t) * 1000, 1))
        assert st == 200, (st, body)
    med = statistics.median(ms)
    return {"booking_ledger_lines": top["n"], "ms": ms, "median_ms": med, "pages": text(body)[0],
            "PASS": med <= 3000, "PLAN": med <= 1500}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("parity", "links", "share", "speed"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    R = globals()[a.part](a)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k != "persons"} | (
        {"persons": {w: {k: (v if not isinstance(v, list) else len(v) if k != "register_list" else v)
                         for k, v in r.items()} for w, r in R["persons"].items()}} if "persons" in R else {}),
        default=str)[:6000])  # fmt: skip


if __name__ == "__main__":
    main()
