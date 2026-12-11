"""EL1 lab meters (Q-315…318, JRN-807…811) on a live-like copy: --base = el1 server, --base2 = a 2nd el1 worker on the
same DB, --r9 = an R9 server on a copy of the same data (wrong-PIN p95 before/after). Lab only."""

import argparse
import io
import json
import os
import random
import statistics
import subprocess
import time

import requests
from PIL import Image

OUT: dict = {"checks": []}
LOCK, UNLOCK = "604917", "8273619405"


def check(name, ok, info=""):
    OUT["checks"].append({"name": name, "ok": bool(ok), "info": info})
    print(("PASS " if ok else "FAIL ") + name, info if not ok else "")


def xff():
    return {"X-Forwarded-For": f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}, 172.69.59.121, 34.149.9.106",
            "x-rate-limit-bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}  # fmt: skip


def staff(base, pin, code="", phone=""):
    t = time.perf_counter()
    r = requests.post(
        f"{base}/api/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, headers=xff(), timeout=60
    )
    return r, (time.perf_counter() - t) * 1000


def body(r):  # the answer without its per-request id
    return _strip(r.json()) if "json" in r.headers.get("content-type", "") else r.text


def _strip(x):
    if isinstance(x, dict):
        return {k: _strip(v) for k, v in x.items() if k != "request_id"}
    return [_strip(v) for v in x] if isinstance(x, list) else x


def p(xs, q):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(q * len(xs)))], 1)


def timing(base, db, home, n):
    """Q-318: wrong-EL (hidden) vs wrong-PIN (real phones), interleaved; counters cleared every 10 rounds."""
    phones = [
        u["pin_phone"]
        for u in db.users.find(
            {"company_id": home, "pin_phone": {"$nin": [None, ""]}, "is_active": True}, {"pin_phone": 1}
        )
    ]
    code = db.companies.find_one({"id": home})["company_code"]
    el, pin, diff = [], [], 0
    for i in range(n):
        if i % 10 == 0:
            for c in ("el_tries", "el_state", "el_blocks"):
                db[c].delete_many({"company_id": home})
            db.users.update_many({"company_id": home}, {"$set": {"pin_failed": 0}, "$unset": {"pin_locked_until": 1}})
        r1, t1 = staff(base, f"{random.randint(0, 999999):06d}".replace(LOCK, "000001"))
        r2, t2 = staff(base, f"{random.randint(0, 999999):06d}".replace(LOCK, "000001"), code, phones[i % len(phones)])
        diff += (r1.status_code, body(r1)) != (r2.status_code, body(r2))
        if r1.status_code == r2.status_code == 401:
            el.append(t1), pin.append(t2)
    return {"n": len(el), "body_or_status_differs": diff, "el_p50": p(el, 0.5), "pin_p50": p(pin, 0.5), "el_p95": p(el, 0.95), "pin_p95": p(pin, 0.95),
            "p50_gap_pct": round(100 * (statistics.median(el) - statistics.median(pin)) / statistics.median(pin), 1)}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    for a in ("--base", "--base2", "--r9", "--db", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--n", type=int, default=200)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    from tools.lab.oa2_common import PIN, V1, Lab

    L = Lab(a.base, a.db)
    L.people(("owner", "admin", "accounts"))
    db, home, B = L.db, L.home, a.base
    owner_h = {"Authorization": f"Bearer {L.tok['owner']}"}
    base_dump = subprocess.run(
        ["mongodump", f"--uri={os.environ['MONGO_URL']}", f"--db={a.db}", "--archive"], capture_output=True
    ).stdout
    base_hits = {c: base_dump.count(c.encode()) for c in (LOCK, UNLOCK)}
    r = requests.put(f"{B}/api/emergency-lock", json={"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LOCK,
                                                        "unlock_code": UNLOCK}, headers=owner_h, timeout=300)  # fmt: skip
    check("REQ-1370 the Owner sets the codes", r.status_code == 200, r.text[:200])
    okey, akey = L.link("owner", "dev-el1-owner"), L.link("accounts", "dev-el1-accounts")
    s, js, _ = L.call("POST", V1 + "/panic", akey)
    check(
        "REQ-1383 panic from an Accounts-role phone → 403, nothing locked",
        s == 403 and db.companies.find_one({"id": home}).get("status") != "Locked",
        s,
    )
    OUT["timing_el1"] = timing(B, db, home, a.n)
    OUT["timing_r9"] = timing(a.r9, db.client["kkt_el1_r9"], home, a.n // 2) if a.r9 != "-" else None  # before (R9)
    adm = db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0, "id": 1, "pin_phone": 1, "pin_hash": 1})
    db.client["kkt_el1_r9"].users.update_one({"id": adm["id"]}, {"$set": {**adm, "pin_temp": False, "pin_failed": 0, "pin_locked_until": None}})  # fmt: skip

    def correct(base, n=60):  # the CORRECT-PIN sign-in, before (R9) / after (EL1)
        ms = []
        for _ in range(n):
            r, t = staff(base, PIN, L.code, adm["pin_phone"])
            assert r.status_code == 200, r.text[:200]
            ms.append(t)
        return {"n": n, "p50": p(ms, 0.5), "p95": p(ms, 0.95)}

    OUT["correct_pin_el1"], OUT["correct_pin_r9"] = correct(B), correct(a.r9)
    print("correct PIN el1", OUT["correct_pin_el1"], "r9", OUT["correct_pin_r9"])
    t = OUT["timing_el1"]
    check("Q-318 wrong-EL vs wrong-PIN: same body/status, p50 within 15 %", not t["body_or_status_differs"] and abs(t["p50_gap_pct"]) <= 15, t)  # fmt: skip

    def reset():
        for c in ("el_tries", "el_state", "el_blocks"):
            db[c].delete_many({"company_id": home})
        db.users.update_many({"company_id": home}, {"$set": {"pin_failed": 0}, "$unset": {"pin_locked_until": 1}})

    reset()
    money = lambda: {c: [db[c].count_documents({"company_id": home}),  # noqa: E731
                         sum(x.get("amount") or 0 for x in db[c].find({"company_id": home}, {"amount": 1}))]
                     for c in ("bookings", "payments", "demands", "refunds", "customers", "leads")}  # fmt: skip
    before = money()
    paths = [
        (m.upper(), path)
        for path, ops in requests.get(f"{B}/api/openapi.json", timeout=30).json()["paths"].items()
        for m in ops
        if m == "get"
    ]
    png = io.BytesIO()
    Image.new("RGB", (8, 8), (10, 120, 10)).save(png, "PNG")
    med = requests.post(f"{B}/api/cms/media", files={"file": ("el.png", png.getvalue(), "image/png")}, headers=owner_h, timeout=60).json()  # fmt: skip
    pub = [x for _m, x in paths if x.startswith("/api/public/") and "{" not in x]
    pub += [f"/api/public/media/{med['id']}"] if med else []
    items = requests.get(f"{B}/api/public/projects", timeout=60).json().get("items", [])[:3]
    pub += [f"/api/public/projects/{x['slug']}" for x in items]
    pub += [x["cover_image"] for x in items if str(x.get("cover_image")).startswith("/api/")]  # the CMS media
    pub_before = {x: requests.get(f"{B}{x}", timeout=60).status_code for x in pub}
    trials, pkey = [], L.link("owner", "dev-el1-owner-q317")
    for _ in range(10):  # Q-317: correct code on worker 1 -> first 409 on worker 2: sign-in, a web session, the phone
        reset()
        web = {"Authorization": f"Bearer {L.login('admin')}"}
        probes = {
            "sign-in": lambda: staff(a.base2, PIN, L.code, L.phone["admin"])[0].status_code,
            "web": lambda: requests.get(f"{a.base2}/api/auth/me", headers=web, timeout=30).status_code,  # noqa: B023
            "phone": lambda: (
                requests.get(
                    f"{a.base2}{V1}/catalog", headers={"Authorization": f"Bearer {pkey}"}, timeout=30
                ).status_code
            ),  # fmt: skip
        }
        assert all(f() != 409 for f in probes.values())
        r, _ = staff(B, LOCK)
        t0, first = time.time(), {}
        while time.time() - t0 < 10 and len(first) < len(probes):
            for k, f in probes.items():
                if k not in first and f() == 409:
                    first[k] = round(time.time() - t0, 2)
            time.sleep(0.1)
        trials.append((r.status_code, first))
        reset()
        staff(B, UNLOCK)
        time.sleep(6)
    sec = [max(f.values()) for _, f in trials if len(f) == 3]
    OUT["q317_trials"] = trials
    check("JRN-808 the hidden 6-digit lock → 409 LOCKED (10 of 10)", all(s == 409 for s, _ in trials), trials)
    check("Q-317 worker 2: sign-in, web session and phone all 409 within 6 s (10 trials)", len(sec) == 10 and max(sec) <= 6, trials)  # fmt: skip
    OUT["q317_max_s"] = max(sec) if sec else None
    reset()
    toks = {w: L.login(w) for w in ("owner", "admin", "accounts")}
    L.tok.update(toks)
    okey = pkey  # max 3 phones per person: the Q-317 phone is reused
    r, _ = staff(B, LOCK)
    check("lock again for the sweep", r.status_code == 409, r.text[:80])
    bad, n = [], 0
    for _m, path in paths:
        if (
            "{" in path
            or not path.startswith("/api/")
            or path.startswith(
                (
                    "/api/public/",
                    "/api/health",
                    "/api/ready",
                    "/api/host-proof",
                    "/api/openapi",
                    "/api/signup",
                    "/api/auth/login-options",
                    "/api/auth/staff/company",
                    "/api/owner-app/",
                )
            )
        ):
            continue
        n += 1
        for w, tk in toks.items():
            st = requests.get(f"{B}{path}", headers={"Authorization": f"Bearer {tk}"}, timeout=60).status_code
            if st not in (409, 404, 401, 403, 405, 422):
                bad.append((w, path, st))
    check(f"Q-316 curtain: {n} company GET routes x 3 roles (old tokens), 0 data answers", not bad, bad[:10])
    pre = ("/lock-state", "/health", "/link")  # public / pre-link answers, no company data
    oa = [x for _m, x in paths if x.startswith(V1) and "{" not in x and not x.endswith(pre)]
    oab = [(x, st) for x in oa if (st := L.call("GET", x, okey)[0]) != 409]
    check(f"Q-316 curtain: {len(oa)} owner-app GET routes with the linked phone → 409", not oab, oab[:10])
    pub_locked = {x: requests.get(f"{B}{x}", timeout=60).status_code for x in pub}
    OUT["public_before"], OUT["public_while_locked"] = pub_before, pub_locked
    check(
        f"REQ-1376 the marketing website + CMS media unchanged while locked ({len(pub)} public GETs, same answers)",
        pub_locked == pub_before,
        {x: (pub_before[x], pub_locked[x]) for x in pub if pub_before[x] != pub_locked[x]},
    )
    s1 = L.call("GET", V1 + "/catalog", okey)[0]
    s2, j2, _ = L.call("GET", V1 + "/lock-state", okey)
    check(
        "REQ-1375 owner app: catalog 409, lock-state {locked: true}",
        s1 == 409 and j2.get("locked") is True,
        (s1, s2, j2),
    )
    pc = requests.get(f"{B}/api/portal/config", timeout=30).status_code
    acc = db.portal_accounts.find_one({"company_id": home, "login_phone": {"$nin": [None, ""]}}, {"login_phone": 1})
    pl = (requests.post(f"{B}/api/portal/auth/login", json={"phone": acc["login_phone"], "password": "Wrong-pw-1"},
                        headers=xff(), timeout=30).status_code if acc else 404)  # fmt: skip
    check(
        "REQ-1376 the customer portal (config + login) answers not found",
        pc == 404 and pl == 404,
        (pc, pl),
    )
    r, _ = staff(B, UNLOCK)
    check(
        "JRN-809 the hidden 10-digit unlock → {unlocked: true}",
        r.status_code == 200 and r.json().get("unlocked") is True,
        r.text[:120],
    )
    time.sleep(6)
    check("REQ-1384 DB counts and money totals identical after lock → unlock", money() == before, (before, money()))
    L.tok["owner"] = L.login("owner")  # the lock ended every session
    okey = L.link("owner", "dev-el1-owner-2")
    s, js, _ = L.call("POST", V1 + "/panic", okey)
    check(
        "REQ-1383 panic from the Owner's phone locks and ends the link",
        s == 200 and js.get("wipe") and db.companies.find_one({"id": home}).get("status") == "Locked",
        (s, js),
    )
    db.el_state.delete_many({"company_id": home})
    db.el_blocks.delete_many({"company_id": home})
    r, _ = staff(B, UNLOCK)
    check("panic → unlock again", r.status_code == 200, r.text[:100])
    dump = subprocess.run(
        ["mongodump", f"--uri={os.environ['MONGO_URL']}", f"--db={a.db}", "--archive"], capture_output=True
    ).stdout
    logs = b"".join(open(f, "rb").read() for f in os.environ.get("EL_LOGS", "").split(",") if f and os.path.exists(f))
    hits = {c: (dump.count(c.encode()) - base_hits[c], logs.count(c.encode())) for c in (LOCK, UNLOCK)}
    check("Q-315 the codes appear nowhere (DB dump bytes, server logs)", all(x == (0, 0) for x in hits.values()), hits)
    OUT["PASS"] = all(c["ok"] for c in OUT["checks"])
    json.dump(OUT, open(a.out, "w"), indent=1, default=str)
    print(
        "EL1 LAB",
        "PASS" if OUT["PASS"] else "FAIL",
        "FAILED:",
        [c["name"][:50] for c in OUT["checks"] if not c["ok"]] or "none",
    )


if __name__ == "__main__":
    main()
