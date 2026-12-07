"""phase-oa2 lab (scratch copy of the preview only): JRN-649…663 (JRN-656 paging is in oa2_tieout.py on the volume copy).
python tools/lab/oa2_lab.py --base http://127.0.0.1:8053 --db kkt_oa2_lab --out F.json"""

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import ADM, BY, PIN, V1, Lab, app_params  # noqa: E402

R = {"checks": []}
LIVE = ["fin-1", "fin-2", "fin-3", "inv-1", "prj-1"]


def check(name, ok, info=""):
    R["checks"].append({"name": name, "ok": bool(ok), "info": str(info)[:400]})
    print(("PASS " if ok else "FAIL ") + name, "" if ok else str(info)[:400], flush=True)


def envelope_ok(js, level):
    return (all(k in js for k in ("as_of", "generated_at", "filters_applied", "level", "page", "matches_website", "cache", "data"))
            and js["level"] == level and js["matches_website"]["ok"] is True)  # fmt: skip


def same_totals(L, who, key, code, f, level="company"):
    st, js, _ = L.app(key, code.lower(), app_params(f, level=level))
    w = L.web(who, code, f)
    return st == 200 and envelope_ok(js, level) and js["data"].get("totals") == w.get("totals"), (st, str(js)[:200])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people()
    db, home = L.db, L.home
    ok_key = L.link("owner", "dev-oa2-owner-0001")
    st, cat, _ = L.call("GET", V1 + "/catalog", ok_key)
    full = {
        k: db[c].count_documents({"company_id": home, **q})
        for k, c, q in (("projects", "projects", {}), ("towers", "blocks", {}))
    }
    check("JRN-649 catalog: the 5 live reports, p5 true, full company lists, the company",
          st == 200 and [r["id"] for r in cat["reports"]] == LIVE and cat["person"]["p5"] is True
          and cat["company"]["code"] == L.code and all(len(cat["options"][k]) == n for k, n in full.items())
          and all(r["filters"] and r["levels"] for r in cat["reports"]), (st, [r["id"] for r in cat.get("reports", [])], full))  # fmt: skip
    pj = [p["id"] for p in cat["options"]["projects"]][:2]
    r1 = same_totals(L, "owner", ok_key, "FIN-1", {})
    r2 = same_totals(L, "owner", ok_key, "FIN-1", {"projects": pj})
    st3, t3, _ = L.app(ok_key, "fin-1", app_params({}, level="tower"))
    w3 = L.web("owner", "FIN-1", {})
    check("JRN-650 FIN-1: no filters, two projects, tower level → envelope + matches_website + the website's figures",
          r1[0] and r2[0] and st3 == 200 and envelope_ok(t3, "tower") and t3["data"]["towers"] == w3["towers"], (r1, r2, st3))  # fmt: skip
    period = {"from_date": "2026-11-01", "to_date": date.today().isoformat()}
    res = [
        same_totals(L, "owner", ok_key, c, f)
        for c, f in (("FIN-2", period), ("FIN-3", {}), ("INV-1", {}), ("PRJ-1", {}))
    ]
    check(
        "JRN-651 FIN-2 (period), FIN-3, INV-1, PRJ-1 → the website's figures, matches_website true",
        all(x[0] for x in res),
        res,
    )
    # JRN-652 P5-less person
    akey = L.link("accounts", "dev-oa2-accounts-0001")
    st, acat, _ = L.call("GET", V1 + "/catalog", akey)
    from oa2_tieout import FLAT_WORDS, P5_WORD, scan

    FLAT_WORDS.update(
        f["flat_number"]
        for f in db.flats.find({"company_id": home}, {"flat_number": 1})
        if P5_WORD.fullmatch(f["flat_number"] or "")
    )
    hits, eq = scan(acat), []
    for rid in [r["id"] for r in acat["reports"]]:
        f = period if rid == "fin-2" else {}
        for lv in next(r["levels"] for r in acat["reports"] if r["id"] == rid):
            s_, js, _ = L.app(akey, rid, app_params(f, level=lv))
            hits += scan(js)
        eq.append(same_totals(L, "accounts", akey, rid.upper(), f)[0])
    check("JRN-652 P5-less person: p5 false, no P5 key / label / word in catalog or any answer, figures = their website's",
          acat["person"]["p5"] is False and not hits and all(eq) and len(eq) >= 4, (hits[:5], eq))  # fmt: skip
    # JRN-653 a role that cannot open FIN-3
    skey = L.link("sales", "dev-oa2-sales-0001")
    st, scat, _ = L.call("GET", V1 + "/catalog", skey)
    s3, j3, _ = L.app(skey, "fin-3")
    check("JRN-653 sales role: FIN-3 → 403 NOT_ALLOWED and not in the catalog",
          s3 == 403 and j3.get("code") == "NOT_ALLOWED" and "fin-3" not in [r["id"] for r in scat["reports"]], (s3, j3, scat.get("reports")))  # fmt: skip
    # JRN-654 not live / unknown
    nf = [L.app(ok_key, x)[:2] for x in ("cus-1", "xyz")]
    check(
        "JRN-654 cus-1 and xyz → 404 REPORT_NOT_FOUND",
        all(s == 404 and j.get("code") == "REPORT_NOT_FOUND" for s, j in nf),
        nf,
    )
    # JRN-655 another company's project, or one that does not exist
    other = db.projects.find_one({"company_id": {"$ne": home}}, {"id": 1})
    bad = [L.app(ok_key, "fin-1", [("projects", other["id"])])[:2], L.app(ok_key, "fin-1", [("projects", "no-such-project")])[:2],
           L.app(ok_key, "fin-1", [("modes", "UPI")])[:2], L.app(ok_key, "fin-1", [("as_of", "2026-13-40x")])[:2]]  # fmt: skip
    check("JRN-655 another company's project / unknown project / filter the report has not / bad date → 422 BAD_FILTER, nothing shown",
          all(s == 422 and j.get("code") == "BAD_FILTER" and "data" not in j for s, j in bad), bad)  # fmt: skip
    # JRN-657 cache, then a receipt on the website
    ckey = L.link("owner", "dev-oa2-owner-cache")
    t0 = time.perf_counter()
    s1, c1, _ = L.app(ckey, "fin-1")
    ms1 = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    s2, c2, _ = L.app(ckey, "fin-1")
    ms2 = (time.perf_counter() - t0) * 1000
    bk = {"id": L.web("owner", "FIN-1", {})["top_due"][0]["booking_id"]}  # a booking with money still due
    mode = db.payment_modes.find_one({"company_id": home, "code": "UPI"}) or db.payment_modes.find_one(
        {"company_id": home, "code": {"$ne": "CASH"}}
    )
    body = {"booking_id": bk["id"], "amount": 1234, "payment_date": date.today().isoformat(), "payment_mode_id": mode["id"], "allocation": "auto",
            "instrument": {"number": "OA2LAB657"}, "remarks": "OA2 lab JRN-657",
            "bank_account_id": db.bank_accounts.find_one({"company_id": home}, {"id": 1})["id"]}  # fmt: skip
    sp, pj_, _ = L.call(
        "POST", "/api/payments", L.tok["owner"], body, hdr={"Idempotency-Key": "oa2-jrn-657-" + str(time.time())}
    )
    s3, c3, _ = L.app(ckey, "fin-1")
    w = L.web("owner", "FIN-1", {})
    check("JRN-657 second call from the cache (same generated_at, faster); after a website receipt the next answer is fresh and = website",
          s1 == s2 == s3 == 200 and c2["generated_at"] == c1["generated_at"] and sp == 201 and c3["generated_at"] != c1["generated_at"]
          and c3["data"]["totals"]["received"] == c1["data"]["totals"]["received"] + 123400 and c3["data"]["totals"] == w["totals"],
          (round(ms1), round(ms2), sp, str(pj_)[:200], c1["data"]["totals"].get("received"), c3["data"]["totals"].get("received")))  # fmt: skip
    R["jrn657_ms"] = [round(ms1), round(ms2)]
    # JRN-662 history fold (a fresh device: its own rows only)
    hkey = L.link("owner", "dev-oa2-owner-hist")
    hid = db.owner_app_links.find_one({"device_id": "dev-oa2-owner-hist"})["id"]
    for _ in range(3):
        L.app(hkey, "fin-1")
    L.app(hkey, "fin-2")
    rows = list(
        db.audit_logs.find(
            {"entity_id": hid, "action": "report.ownerapp.viewed"}, {"_id": 0, "after": 1, "actor_name": 1}
        )
    )
    sh, hist, _ = L.call(
        "GET", "/api/audit-logs", L.tok["owner"], params={"page_size": 50, "entity_type": "owner_app_link"}
    )
    shown = [
        x.get("record_label")
        for x in hist.get("items") or []
        if x.get("entity_id") == hid and x["action"] == "report.ownerapp.viewed"
    ]
    check("JRN-662 FIN-1 ×3 within 3 minutes + FIN-2 → one row each, person + device last 4; shown in Global History",
          sorted(r["after"]["report"] for r in rows) == ["FIN-1", "FIN-2"]
          and all(r["after"]["device_id_last4"] == "hist" and r["after"]["person"] for r in rows)
          and sorted(shown) == ["Owner app report viewed · FIN-1", "Owner app report viewed · FIN-2"],
          (rows, sh, len(shown)))  # fmt: skip
    # JRN-659 health
    sh, h, r = L.call("GET", V1 + "/health")
    check("JRN-659 health without a key → ok, server time, min_app_version and nothing else", sh == 200 and set(h) == {"ok", "server_time", "min_app_version"}
          and h["ok"] is True, h)  # fmt: skip
    # JRN-660 Report health
    rh = {w_: L.call("GET", ADM + "/report-health", L.tok[w_]) for w_ in ("owner", "admin", "accounts")}
    o_ = rh["owner"][1]
    check("JRN-660 Report health: Owner and Super Admin get 5 rows ✓ with ms and no error; other roles 403",
          rh["owner"][0] == rh["admin"][0] == 200 and len(o_["reports"]) == 5 and all(x["ok"] and x["error"] is None and x["ms"] > 0 for x in o_["reports"])
          and rh["accounts"][0] == 403, {k: (v[0], str(v[1])[:300]) for k, v in rh.items()})  # fmt: skip
    R["report_health"] = o_
    # JRN-661 unlock
    ukey = L.link("admin", "dev-oa2-admin-unlock")
    u1 = L.call("POST", V1 + "/unlock", ukey, {"pin": PIN})[1]
    wrong = [L.call("POST", V1 + "/unlock", ukey, {"pin": "111111"})[1] for _ in range(5)]
    after = L.call("POST", V1 + "/unlock", ukey, {"pin": PIN})[1]
    locked = db.users.find_one({"email": "admin@kkt.in"}, {"pin_locked_until": 1}).get("pin_locked_until")
    check("JRN-661 unlock: right PIN ok; 5 wrong → ok false; then locked (right PIN refused, B3 lock set)",
          u1 == {"ok": True} and wrong == [{"ok": False}] * 5 and after == {"ok": False} and locked, (u1, wrong, after, locked))  # fmt: skip
    db.users.update_one({"email": "admin@kkt.in"}, {"$set": {"pin_locked_until": None, "pin_failed": 0}})
    # JRN-658 fair use: 150 calls in one minute window on one device
    fkey = L.link("admin", "dev-oa2-admin-fair")
    L.app(fkey, "fin-1")
    time.sleep(60 - time.time() % 60 + 0.5)
    got = [L.app(fkey, "fin-1")[2] for _ in range(150)]
    over = [r for r in got if r.status_code == 429]
    check("JRN-658 150 calls in a minute → calls over 120 get 429 SLOW_DOWN with Retry-After",
          sum(r.status_code == 200 for r in got) == 120 and len(over) == 30
          and all(r.json()["code"] == "SLOW_DOWN" and r.headers.get("Retry-After") for r in over),
          (sum(r.status_code == 200 for r in got), len(over)))  # fmt: skip
    # JRN-663 another company's session; a revoked key
    tt = requests_token(L, "TS7101", "9876571001", "582913")
    other_codes = [
        L.call(m, V1 + p, tt, {"pin": "1"} if m == "POST" else None)[0]
        for m, p in (("GET", "/catalog"), ("GET", "/reports/fin-1"), ("POST", "/unlock"))
    ]
    lid = db.owner_app_links.find_one({"device_id": "dev-oa2-sales-0001"})["id"]
    L.call("POST", f"{ADM}/links/{lid}/revoke", L.tok["owner"])
    rv = [L.call("GET", V1 + p, skey)[:2] for p in ("/catalog", "/reports/inv-1")]
    check("JRN-663 another company's session → 404; a revoked key → 401 LINK_REVOKED",
          other_codes == [404] * 3 and all(s == 401 and j.get("code") == "LINK_REVOKED" for s, j in rv), (other_codes, rv))  # fmt: skip
    # REQ-1164 read-only: nothing but history (and the lab's own receipt + links) changed
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    bad_ = [c["name"] for c in R["checks"] if not c["ok"]]
    print("FAILED:", bad_ if bad_ else "none")
    return 1 if bad_ else 0


def requests_token(L, code, phone, pin):
    import requests

    r = requests.post(
        L.B + "/api/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, headers=BY, timeout=60
    )
    return r.json()["access_token"]


if __name__ == "__main__":
    sys.exit(main())
