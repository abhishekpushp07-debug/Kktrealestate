"""phase-oa2-r5 lab (scratch copies only): Q-292 / JRN-754…756. python tools/lab/oa2r5_flood.py MODE --base URL --db DB --out F.json
flood:  website baseline, then 500 distinct made-up tokens (100 bot threads, each token sent 10× per round) for --secs while 1 real
        linked phone reads reports at its own pace (≤ 120/min, 2 at once) and staff use the website.
unlink: the same, with the real phone unlinking itself mid-run; no call sent after the unlink answered may get 200.
setup / flood_only / first: the restart run (JRN-755); the shell restarts the server between flood_only and first.
Lab DB writes: PINs, links."""

import argparse
import json
import sys
import threading
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import V1, Lab, app_params
from oa2r4_burst import p95, staff_loop

REPORTS = ["fin-1", "fin-2", "fin-3", "inv-1", "prj-1"]
FAKES = [f"fake-r5-{i:03d}-" + "q" * 30 for i in range(500)]


FRESH = {"on": False}  # --fresh-tokens: every call a never-seen token (the known-bad cache never helps)


def bots(base, stop, out, n=100):
    """n bot threads over the 500 tokens: one round sends each token 10 times (≈ 10 concurrent per token)."""

    def bot(i):
        s = requests.Session()
        k = i
        while not stop.is_set():
            tok = f"fresh-{i}-{k}-" + "z" * 30 if FRESH["on"] else FAKES[k % 500]
            k += n // 10
            try:
                r = s.get(
                    base + f"{V1}/reports/fin-1",
                    params=app_params({}),
                    headers={"Authorization": "Bearer " + tok},
                    timeout=60,
                )
                out.append(r.status_code)
            except requests.ConnectionError:
                s = requests.Session()
                out.append(0)
                time.sleep(0.2)

    ts = [threading.Thread(target=bot, args=(i,), daemon=True) for i in range(n)]
    [t.start() for t in ts]
    return ts


def phone(base, key, stop, out, gap=1.4, unlink_at=None, mark=None):
    """The real phone: 2 callers, each one call per `gap` s (≈ 85/min in all); a 429 waits its Retry-After (README §10)."""

    def caller(j):
        s, i = requests.Session(), j
        while not stop.is_set():
            t0 = time.time()
            try:
                r = s.get(base + f"{V1}/reports/{REPORTS[i % 5]}", params=app_params({}),
                          headers={"Authorization": "Bearer " + key}, timeout=60)  # fmt: skip
                code = r.json().get("code") if r.status_code != 200 else None
                out.append((t0, r.status_code, code, (time.time() - t0) * 1000, r.headers.get("Retry-After")))
                wait = float(r.headers.get("Retry-After") or 0) if r.status_code == 429 else gap
            except requests.ConnectionError:
                s, wait = requests.Session(), 1
                out.append((t0, 0, None, 0, None))
            i += 1
            stop.wait(max(0.0, wait - (time.time() - t0)) if wait == gap else wait)

    ts = [threading.Thread(target=caller, args=(j,), daemon=True) for j in range(2)]
    [t.start() for t in ts]
    if unlink_at is not None:
        time.sleep(unlink_at)
        r = requests.post(base + f"{V1}/unlink", headers={"Authorization": "Bearer " + key}, timeout=60)
        mark.update(status=r.status_code, done=time.time())
    return ts


def count(xs):
    return {str(k): xs.count(k) for k in sorted(set(xs))}


def run(L, key, secs, unlink_at=None, flood=True):
    stop, web, fakes, calls, mark = threading.Event(), [], [], [], {}
    st = [threading.Thread(target=staff_loop, args=(L, L.tok["admin"], stop, web), daemon=True) for _ in range(3)]
    [t.start() for t in st]
    first = requests.get(
        L.B + f"{V1}/reports/fin-1", params=app_params({}), headers={"Authorization": "Bearer " + key}, timeout=60
    )
    calm = []  # the phone with no flood (Q-293 second half)
    ph = phone(L.B, key, stop, calm)
    time.sleep(12)
    stop.set()
    [t.join() for t in ph]
    stop.clear()
    n_base = len(web)
    bt = bots(L.B, stop, fakes) if flood else []
    time.sleep(3)
    ph = phone(L.B, key, stop, calls, unlink_at=unlink_at, mark=mark)
    time.sleep(secs)
    stop.set()
    [t.join() for t in ph + bt + st]
    base, during = web[:n_base], web[n_base:]
    codes = [c for _, c, *_ in calls]
    ok = codes.count(200)
    R = {
        "first_call": first.status_code,
        "phone_calls": len(calls),
        "phone_status": count(codes),
        "phone_codes": count([c for _, s, c, *_ in calls if s != 200]),
        "phone_share_200": round(ok / len(calls), 4) if calls else None,
        "phone_p95_ms_flood": round(p95([m for _, s, _, m, _ in calls if s == 200]) or 0, 1),
        "phone_p95_ms_calm": round(p95([m for _, s, _, m, _ in calm if s == 200]) or 0, 1),
        "phone_calm_status": count([c for _, c, *_ in calm]),
        "fake_calls": len(fakes),
        "fake_status": count(fakes),
        "web_during_status": count([s for _, s, _ in during]),
        "web_p95_base_ms": round(p95([m for *_, m in base]) or 0, 1),
        "web_p95_during_ms": round(p95([m for *_, m in during]) or 0, 1),
    }
    fives = [s for s in codes + fakes if s >= 500] + [s for _, s, _ in web if s >= 500]
    R["five_xx"] = len(fives)
    if unlink_at is None:
        R["PASS"] = (first.status_code == 200 and R["phone_share_200"] >= 0.95 and set(fakes) <= {401, 429}
                     and not fives and all(200 <= s < 300 for _, s, _ in web))  # fmt: skip
    else:
        after = [(s, c) for t0, s, c, *_ in calls if t0 > mark["done"]]
        R["unlink"] = {
            "status": mark.get("status"),
            "calls_after": len(after),
            "after": count([f"{s} {c}" for s, c in after]),
        }
        R["PASS"] = (mark.get("status") == 200 and bool(after) and all(s == 401 and c == "LINK_REVOKED" for s, c in after)
                     and not fives)  # fmt: skip
    return R


def first_through(base, key, limit=120):
    """After a restart: the phone keeps calling, waiting Retry-After on 429 and 1 s on no answer, until it gets 200."""
    t0, tries, seen = time.time(), 0, []
    s = requests.Session()
    while time.time() - t0 < limit:
        tries += 1
        try:
            r = s.get(
                base + f"{V1}/reports/fin-1",
                params=app_params({}),
                headers={"Authorization": "Bearer " + key},
                timeout=60,
            )
        except requests.ConnectionError:
            s = requests.Session()
            seen.append(0)
            time.sleep(1)
            continue
        seen.append(r.status_code)
        if r.status_code == 200:
            return {"seconds_to_200": round(time.time() - t0, 2), "tries": tries, "seen": count(seen)}
        time.sleep(float(r.headers.get("Retry-After") or 1))
    return {"seconds_to_200": None, "tries": tries, "seen": count(seen)}


def phone_only(base, key, n=100):
    """Q-293 (second half): the real phone alone, warm, one report call per 0.55 s (under its 120/min)."""
    s, ms, codes = requests.Session(), [], []
    for i in range(n + 5):
        t0 = time.time()
        r = s.get(
            base + f"{V1}/reports/{REPORTS[i % 5]}",
            params=app_params({}),
            headers={"Authorization": "Bearer " + key},
            timeout=60,
        )
        if i >= 5:
            codes.append(r.status_code)
            ms.append((time.time() - t0) * 1000)
        time.sleep(max(0.0, 0.55 - (time.time() - t0)))
    return {"calls": n, "status": count(codes), "p50_ms": round(sorted(ms)[n // 2], 2), "p95_ms": round(p95(ms), 2),
            "PASS": codes.count(200) == n}  # fmt: skip


def xproc(b1, b2, key):
    """JRN-756 across processes: the key is known-good on BOTH; unlink on process 1; process 2 (whose known-good entry is
    stale) must answer 401 LINK_REVOKED from the real auth on the very next call."""

    def get(b):
        r = requests.get(
            b + f"{V1}/reports/fin-1", params=app_params({}), headers={"Authorization": "Bearer " + key}, timeout=60
        )
        return r.status_code, r.json().get("code") if r.status_code != 200 else None

    def lane(b):
        return requests.get(b + "/api/health", timeout=30).status_code

    before = [get(b1), get(b2), get(b2)]
    un = requests.post(b1 + f"{V1}/unlink", headers={"Authorization": "Bearer " + key}, timeout=60).status_code
    after = [get(b2), get(b1), get(b2), get(b2)]
    R = {"before": before, "unlink": un, "after": after, "health": [lane(b1), lane(b2)]}
    R["PASS"] = all(s == 200 for s, _ in before) and un == 200 and all(x == (401, "LINK_REVOKED") for x in after)
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["flood", "unlink", "setup", "flood_only", "first", "xproc", "phone"])
    ap.add_argument("--base2", help="xproc: a second server process on the same DB")
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--secs", type=float, default=30)
    ap.add_argument("--key-file")
    ap.add_argument("--fresh-tokens", action="store_true")
    a = ap.parse_args()
    FRESH["on"] = a.fresh_tokens
    if a.mode == "flood_only":
        stop, fakes = threading.Event(), []
        ts = bots(a.base, stop, fakes)
        time.sleep(a.secs)
        stop.set()
        [t.join() for t in ts]
        R = {"fake_calls": len(fakes), "fake_status": count(fakes), "PASS": not [s for s in fakes if s >= 500]}
    elif a.mode == "first":
        R = first_through(a.base, Path(a.key_file).read_text().strip())
        R["PASS"] = R["seconds_to_200"] is not None
    else:
        L = Lab(a.base, a.db)
        L.people(("owner", "admin"))
        key = L.link("owner", "dev-r5-real-0001")
        if a.mode == "phone":
            R = phone_only(L.B, key)
        elif a.mode == "xproc":
            R = xproc(a.base, a.base2, key)
        elif a.mode == "setup":
            Path(a.key_file).write_text(key)
            R = {"PASS": True}
        else:
            R = run(L, key, a.secs, unlink_at=a.secs / 2 if a.mode == "unlink" else None)
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps(R))
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
