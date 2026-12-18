"""5S baseline: open the main screens on a throttled phone profile (Fast 4G: 150 ms RTT, 1.6 Mbps down, 750 kbps up,
4x CPU slowdown) and record tap→ready, API calls, KB transferred and server ms per screen.
Usage: python tools/speed_baseline.py <base_url> <out.md> [booking_id]"""

import json
import os
import sys
import time

from _env import DEMO_PASSWORD
from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
EMAIL = os.environ.get("KKT_EMAIL", "admin@kkt.in")
NET = {"offline": False, "latency": 150, "downloadThroughput": 1.6e6 / 8, "uploadThroughput": 750e3 / 8}


def main():
    rows = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
                            user_agent="Mozilla/5.0 (Linux; Android 13; Pixel 7) Mobile Chrome/124")  # fmt: skip
        pg = ctx.new_page()
        cdp = ctx.new_cdp_session(pg)
        cdp.send("Network.enable")
        cdp.send("Network.emulateNetworkConditions", NET)
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        reqs, inflight = {}, set()

        def on_req(e):
            u = e["request"]["url"]
            reqs[e["requestId"]] = {"url": u, "t0": time.perf_counter(), "api": "/api/" in u, "bytes": 0, "sv": None}
            if u.startswith(BASE) and "/speed/beacon" not in u:  # same-origin work (chunks + API) makes a screen
                inflight.add(e["requestId"])

        def on_resp(e):
            r = reqs.get(e["requestId"])
            if r:
                st = {k.lower(): v for k, v in e["response"]["headers"].items()}.get("server-timing", "")
                for part in st.split(","):
                    if part.strip().startswith("total;dur="):
                        r["sv"] = float(part.split("=")[1])

        def on_done(e, failed=False):
            r = reqs.get(e["requestId"])
            if r:
                r["bytes"] = 0 if failed else e.get("encodedDataLength", 0)
                r["t1"] = time.perf_counter()
            inflight.discard(e["requestId"])

        cdp.on("Network.requestWillBeSent", on_req)
        cdp.on("Network.responseReceived", on_resp)
        cdp.on("Network.loadingFinished", on_done)
        cdp.on("Network.loadingFailed", lambda e: on_done(e, True))

        def measure(name, act, ready_sel=None, quiet=1.5, cap=60):
            mark = set(reqs)
            t0 = time.perf_counter()
            act()
            if ready_sel:
                pg.wait_for_selector(ready_sel, timeout=cap * 1000)
            last = time.perf_counter()
            while time.perf_counter() - t0 < cap:
                pg.wait_for_timeout(100)
                for k in [k for k in inflight if time.perf_counter() - reqs[k]["t0"] > 8]:
                    inflight.discard(k)  # streams / long polls never count as screen work
                    reqs[k]["stream"] = True
                if inflight:
                    last = time.perf_counter()
                elif time.perf_counter() - last >= quiet:
                    break
            new = [r for k, r in reqs.items() if k not in mark]
            api = [r for r in new if r["api"] and "/speed/beacon" not in r["url"] and not r.get("stream")]
            own = [
                r for r in new if r["url"].startswith(BASE) and "/speed/beacon" not in r["url"] and not r.get("stream")
            ]
            ends = [r.get("t1", last) for r in own] or [t0]
            ready = max(max(ends), t0) - t0
            row = {"screen": name, "ready_ms": round(ready * 1000), "calls": len(api),
                   "api_kb": round(sum(r["bytes"] for r in api) / 1024, 1),
                   "static_kb": round(sum(r["bytes"] for r in new if not r["api"]) / 1024, 1),
                   "server_ms": round(sum(r["sv"] or 0 for r in api)),
                   "max_server_ms": round(max([r["sv"] or 0 for r in api] or [0])),
                   "slowest": sorted(((round(((r.get("t1") or last) - r["t0"]) * 1000), r["url"].split("/api")[-1][:60])
                                      for r in api), reverse=True)[:3]}  # fmt: skip
            rows.append(row)
            print(json.dumps(row), flush=True)

        def go(path):
            return lambda: pg.evaluate(
                "p => { history.pushState({}, '', p); dispatchEvent(new PopStateEvent('popstate')) }", path
            )

        measure("Login (cold cache, first load)", lambda: pg.goto(BASE + "/login"), '[data-testid="login-email-input"]')
        pg.fill('[data-testid="login-email-input"]', EMAIL)
        pg.fill('[data-testid="login-password-input"]', os.environ.get("KKT_PASSWORD", DEMO_PASSWORD))
        measure("Home (after sign-in)", lambda: pg.keyboard.press("Enter"))
        bid = sys.argv[3] if len(sys.argv) > 3 else None
        if not bid:
            bid = pg.evaluate("() => fetch('/api/bookings?page_size=1',{headers:{}}).then(r=>r.status)")
        screens = [("Bookings", "/bookings"), ("A booking", f"/bookings/{bid}"), ("Customers", "/customers"),
                   ("Masters", "/masters"), ("Reports", "/reports"), ("A v3 report (collections)", "/reports/v3/collections"),
                   ("Universal", "/reports/universal"), ("Home (again)", "/")]  # fmt: skip
        for rnd in ("first", "repeat"):
            for n, path in screens:
                measure(f"{n} · {rnd}", go(path))
        b.close()
    with open(OUT, "a") as fh:
        fh.write(
            "\n| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |\n"
        )
        fh.write("|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            sl = "; ".join(f"{ms} {u}" for ms, u in r["slowest"])
            fh.write(f"| {r['screen']} | {r['ready_ms']} | {r['calls']} | {r['api_kb']} | {r['static_kb']} | "
                     f"{r['server_ms']} | {r['max_server_ms']} | {sl} |\n")  # fmt: skip


main()
