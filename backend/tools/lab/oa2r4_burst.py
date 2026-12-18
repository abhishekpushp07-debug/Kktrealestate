"""phase-oa2-r4 lab (scratch copies only): Q-290 / JRN-748, JRN-749. python tools/lab/oa2r4_burst.py --base URL --db DB --out F.json
Website-only baseline (15 s), then 3 waves of owner-app bursts (140 concurrent from one device, and 20 devices × 10 concurrent) while
staff use the website. Owner calls must answer only 200 / 429 SLOW_DOWN + Retry-After; website calls must all be 2xx. Lab DB writes: PINs, links."""

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import BY, V1, Lab, app_params
from oa2_speed import clones
from r3_speed_ab import screens

REPORTS = ["fin-1", "fin-2", "fin-3", "inv-1", "prj-1"]


def p95(xs):
    xs = sorted(xs)
    return xs[int(0.95 * (len(xs) - 1))] if xs else None


def staff_loop(L, tok, stop, out):
    scr = {n: v for n, v in screens(L.B, {"Authorization": "Bearer " + tok}).items() if not v[0].startswith("POST")}
    s, h = requests.Session(), {"Authorization": "Bearer " + tok, **BY}
    while not stop.is_set():
        for name, (path, params) in scr.items():
            t = time.perf_counter()
            try:
                st = s.get(L.B + path, params=params, headers=h, timeout=120).status_code
            except requests.ConnectionError:
                s, st = requests.Session(), 0
            out.append((name, st, (time.perf_counter() - t) * 1000))


_TL = threading.local()


def owner_call(L, key, rid):
    """One kept-alive connection per caller thread (as a phone keeps its connection): fresh sockets for every call exhaust the
    lab client's 1024 ephemeral ports (EADDRNOTAVAIL), which is not a server drop. A reset on a REUSED idle connection is the
    keep-alive close race (the server closed it after 5 s idle as the next call left); like a phone's HTTP client, retry that
    once on a new connection and count it as "stale_retry". Anything else, or a second failure, is a dropped call (status 0)."""
    for attempt in (1, 2):
        s = getattr(_TL, "s", None)
        reused = s is not None
        s = s or requests.Session()
        _TL.s = s
        try:
            r = s.get(
                L.B + f"{V1}/reports/{rid}",
                params=app_params({}),
                headers={"Authorization": "Bearer " + key},
                timeout=120,
            )
            tag = "stale_retry" if attempt == 2 else None
            return (
                r.status_code,
                r.headers.get("Retry-After"),
                (r.json() if r.status_code == 429 else {}).get("code") or tag,
            )
        except requests.ConnectionError as e:
            _TL.s = None
            if attempt == 1 and reused and isinstance(e.args[0] if e.args else None, Exception) and "aborted" in str(e):
                continue
            return 0, None, f"{type(e).__name__}: {str(e)[-90:]}"


def phase(L, tok, calls, secs_before=15):
    """calls: list of (key, rid) fired at once, 3 waves 4 s apart; website staff (3 loops) run throughout."""
    stop, web = threading.Event(), []
    ts = [threading.Thread(target=staff_loop, args=(L, tok, stop, web), daemon=True) for _ in range(3)]
    [t.start() for t in ts]
    time.sleep(secs_before)
    n_base = len(web)
    out = []
    with ThreadPoolExecutor(len(calls)) as ex:
        for _ in range(3):
            out += list(ex.map(lambda c: owner_call(L, *c), calls))
            time.sleep(4)
    stop.set()
    [t.join() for t in ts]
    base, during = web[:n_base], web[n_base:]
    st = {}
    for s, *_ in out:
        st[s] = st.get(s, 0) + 1
    slow = [x for x in out if x[0] == 429]
    drops = [x[2] for x in out if x[0] == 0]
    ws = [s for _, s, _ in during]
    res = {
        "owner_calls": len(out),
        "owner_status": st,
        "dropped_types": {c: drops.count(c) for c in set(drops)},
        "slow_ok": all(ra and c == "SLOW_DOWN" for _, ra, c in slow),
        "stale_retry": sum(1 for x in out if x[2] == "stale_retry"),
        "web_base_n": len(base),
        "web_during_n": len(during),
        "web_during_status": {str(k): ws.count(k) for k in set(ws)},
        "web_p95_base_ms": round(p95([m for *_, m in base]) or 0, 1),
        "web_p95_during_ms": round(p95([m for *_, m in during]) or 0, 1),
    }
    res["web_p95_change_pct"] = (
        round(100 * (res["web_p95_during_ms"] / res["web_p95_base_ms"] - 1), 1) if res["web_p95_base_ms"] else None
    )
    res["PASS"] = (set(st) <= {200, 429} and st.get(200, 0) > 0 and res["slow_ok"] and bool(during)
                   and all(200 <= s < 300 for _, s, _ in web))  # fmt: skip
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "admin"))
    one = L.link("owner", "dev-r4-one-0001")
    many = [
        L.link("x", f"dev-r4-many-{i:02d}", phone=ph) for i, ph in enumerate(p for p in clones(L, 7) for _ in range(3))
    ][:20]
    R = {"one_device_140": phase(L, L.tok["admin"], [(one, "fin-1")] * 140),
         "many_20x10": phase(L, L.tok["admin"], [(k, REPORTS[j % 5]) for k in many for j in range(10)])}  # fmt: skip
    R["PASS"] = all(v["PASS"] for v in R.values())
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps(R))
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
