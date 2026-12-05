"""phase-oa2-r1 lab (scratch copies only): JRN-672…675, 677, 678 and Q-255. python tools/lab/oa2r1_lab.py --base URL --db DB
--out F.json [--overload-secs 60] [--skip-receipt]. Lab DB writes: PINs, links, load people, one receipt (JRN-677)."""

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import ADM, BY, V1, Lab, app_params  # noqa: E402
from oa2_speed import clones  # noqa: E402
from r3_speed_ab import screens  # noqa: E402

R: dict = {"checks": []}
REPORTS = ["fin-1", "fin-2", "fin-3", "inv-1", "prj-1"]


def check(name, ok, info=""):
    R["checks"].append({"name": name, "ok": bool(ok), "info": info})
    print(("PASS " if ok else "FAIL ") + name, str(info)[:300], flush=True)


def cold_filters(code: str, i: int) -> dict:  # a fresh as-of / period per call: a cold build every time
    day = (date(2024, 1, 1) + timedelta(days=i)).isoformat()
    return {"from_date": day, "to_date": "2026-11-30"} if code == "fin-2" else {"as_of": day}


def jrn672(L, k1, k2):
    f = cold_filters("fin-3", 900)
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.map(lambda k: L.app(k, "fin-3", app_params(f)), (k1, k2))
    w = L.web("owner", "FIN-3", f)
    ok = a[0] == b[0] == 200 and a[1]["generated_at"] == b[1]["generated_at"] and a[1]["data"] == b[1]["data"]
    check("JRN-672 two phones, same person + filters, same moment, nothing cached → one build (same generated_at), "
          "identical answers, matches_website, = website", ok and a[1]["matches_website"] and a[1]["data"]["totals"] == w["totals"],
          (a[0], b[0], a[1].get("generated_at"), b[1].get("generated_at")))  # fmt: skip


def jrn674(L, keys):
    st, seen = [], []
    for k in keys:
        s, cat, _ = L.call("GET", V1 + "/catalog", k)
        st.append(s)
        for rid in REPORTS:
            s, js, _ = L.app(k, rid)
            st.append(s)
            seen.append(js.get("matches_website"))
        proj = [p["id"] for p in cat["options"]["projects"]]
        for f in (
            {"projects": proj[:1]},
            {"projects": proj[1:2] or proj[:1]},
            {"towers": [cat["options"]["towers"][0]["id"]]},
        ):
            s, js, _ = L.app(k, "fin-1", app_params(f))
            st.append(s)
            seen.append(js.get("matches_website"))
        time.sleep(1)
    check(f"JRN-674 / Q-255a {len(keys)} phone(s) at normal pace: catalog + 5 reports + 3 filter changes → 0 × 429, "
          "matches_website on every answer", 429 not in st and set(st) == {200} and all(seen), {s: st.count(s) for s in set(st)})  # fmt: skip


def overload(L, keys, secs, web_tok):
    """JRN-673 / JRN-675 / Q-255b: len(keys) devices × 60 cold calls a minute; meanwhile staff use the website."""
    stop, out, web, lock = threading.Event(), [], [], threading.Lock()
    scr = {n: v for n, v in screens(L.B, {"Authorization": "Bearer " + web_tok}).items() if not v[0].startswith("POST")}
    seq = iter(range(10**6))

    def device(key):
        s, nxt = requests.Session(), time.monotonic()
        while not stop.is_set():
            with lock:
                i = next(seq)
            rid = REPORTS[i % 5]
            t = time.perf_counter()
            r = s.get(L.B + f"{V1}/reports/{rid}", params=app_params(cold_filters(rid, i)), headers={"Authorization": "Bearer " + key},
                      timeout=120)  # fmt: skip
            with lock:
                out.append((r.status_code, r.headers.get("Retry-After"), (r.json() if r.status_code == 429 else {}).get("code"),
                            round((time.perf_counter() - t) * 1000)))  # fmt: skip
            nxt += 1.0
            time.sleep(max(0, nxt - time.monotonic()))

    def staff():
        s = requests.Session()
        h = {"Authorization": "Bearer " + web_tok, **BY}
        while not stop.is_set():
            for name, (path, params) in scr.items():
                r = s.get(L.B + path, params=params, headers=h, timeout=120)
                web.append((name, r.status_code))
            r = s.post(L.B + "/api/powerful/fin/FIN-1", json={"filters": {}}, headers=h, timeout=120)
            web.append(("website FIN-1", r.status_code))

    ts = [threading.Thread(target=device, args=(k,), daemon=True) for k in keys] + [
        threading.Thread(target=staff, daemon=True)
    ]
    [t.start() for t in ts]
    time.sleep(secs)
    stop.set()
    [t.join() for t in ts]
    st = {}
    for s, *_ in out:
        st[s] = st.get(s, 0) + 1
    slow = [x for x in out if x[0] == 429]
    R["overload"] = {"calls": len(out), "status": st, "slow_down_429": len(slow), "slow_down_ms_max": max((x[3] for x in slow), default=0),
                     "web_status": {f"{n}:{s}": web.count((n, s)) for n, s in set(web)}}  # fmt: skip
    check(
        "Q-255b / JRN-673 overload → 0 × 5xx; every 429 is SLOW_DOWN with Retry-After; some calls answered 200",
        not any(s >= 500 for s in st) and all(ra and c == "SLOW_DOWN" for _, ra, c, _ in slow) and st.get(200, 0) > 0,
        R["overload"],
    )
    check("JRN-675 during the overload every website request (screens + a website report) answers 2xx, none 429 / SLOW_DOWN",
          web and all(200 <= s < 300 for _, s in web), R["overload"]["web_status"])  # fmt: skip
    # JRN-673: a phone that got 429 retries after Retry-After and gets its answer
    if slow:
        i = next(seq)
        f, got = cold_filters("fin-3", i), None
        for _ in range(8):
            r = requests.get(
                L.B + f"{V1}/reports/fin-3",
                params=app_params(f),
                headers={"Authorization": "Bearer " + keys[0]},
                timeout=120,
            )
            if r.status_code != 429:
                got = r
                break
            time.sleep(int(r.headers["Retry-After"]) + 0.2)
        check("JRN-673 after Retry-After the phone retries and gets its answer", got is not None and got.status_code == 200,
              got.status_code if got is not None else None)  # fmt: skip


def jrn677(L, key):
    db, home = L.db, L.home
    w0 = L.web("owner", "FIN-3", {})
    s0, a0, _ = L.app(key, "fin-3")
    bk = (w0.get("debtors") or w0.get("rows") or [{}])[0].get("booking_id") or L.web("owner", "FIN-1", {})["top_due"][
        0
    ]["booking_id"]
    mode = db.payment_modes.find_one({"company_id": home, "code": "UPI"}) or db.payment_modes.find_one(
        {"company_id": home, "code": {"$ne": "CASH"}}
    )
    body = {"booking_id": bk, "amount": 4321, "payment_date": date.today().isoformat(), "payment_mode_id": mode["id"], "allocation": "auto",
            "instrument": {"number": "OA2R1LAB677"}, "remarks": "OA2-r1 lab JRN-677",
            "bank_account_id": db.bank_accounts.find_one({"company_id": home}, {"id": 1})["id"]}  # fmt: skip
    sp, pj, _ = L.call(
        "POST", "/api/payments", L.tok["owner"], body, hdr={"Idempotency-Key": "oa2r1-677-" + str(time.time())}
    )
    s1, a1, _ = L.app(key, "fin-3")
    w1 = L.web("owner", "FIN-3", {})
    check("JRN-677 a receipt that changes a due → the phone's FIN-3 shows the new due (not the reused old figure) and = website",
          s0 == s1 == 200 and sp == 201 and a0["data"]["totals"] == w0["totals"] and a1["data"]["totals"] == w1["totals"]
          and a1["data"]["totals"] != a0["data"]["totals"] and a1["generated_at"] != a0["generated_at"],
          (sp, str(pj)[:120], a0["data"]["totals"].get("due"), a1["data"]["totals"].get("due")))  # fmt: skip


def jrn678(L):
    s, js, _ = L.call("GET", ADM + "/report-health", L.tok["owner"])
    rows = js.get("reports") or []
    check(
        "JRN-678 Report health → ✓ for all 5 live reports, with times, no error",
        s == 200 and len(rows) == 5 and all(r["ok"] and r["ms"] > 0 and not r["error"] for r in rows),
        [(r["code"], r["ms"]) for r in rows],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--overload-secs", type=int, default=60)
    ap.add_argument("--skip-receipt", action="store_true")
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "admin"))
    k = [L.link("owner", f"dev-r1-owner-{i}") for i in range(3)]
    jrn672(L, k[0], k[1])
    jrn674(L, k)
    jrn678(L)
    if not a.skip_receipt:
        jrn677(L, k[2])
    load = [
        L.link("x", f"dev-r1-load-{i:02d}", phone=ph) for i, ph in enumerate(p for p in clones(L, 7) for _ in range(3))
    ][:20]
    overload(L, load, a.overload_secs, L.tok["admin"])
    R["PASS"] = all(c["ok"] for c in R["checks"])
    Path(a.out).write_text(json.dumps(R, indent=1))
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
