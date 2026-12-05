"""5S S3b: which JS/CSS a cold phone load fetches, and its gzip size (level 6, per file as served).
python tools/lab/first_load.py <base> [out.json] — login cold (until the login form is usable), then Home first, then Home repeat."""

import gzip
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _env import DEMO_PASSWORD  # noqa: E402

BASE = sys.argv[1].rstrip("/")
BUILD = os.environ.get("FL_BUILD") or os.path.join(os.path.dirname(__file__), "..", "..", "..", "frontend", "build")


def gz(url):
    p = os.path.join(BUILD, url.split(BASE, 1)[-1].split("?")[0].lstrip("/"))
    return len(gzip.compress(open(p, "rb").read(), 6)) if os.path.isfile(p) else 0


def phase(pg, seen, fn):
    before = set(seen)
    t0 = time.perf_counter()
    fn()
    ms = round(
        (time.perf_counter() - t0) * 1000
    )  # the screen is usable here; chunks fetched after it are counted apart
    usable = list(seen)
    n = -1
    while n != len(seen):  # then let idle prefetches finish (no new request for 3 s)
        n = len(seen)
        pg.wait_for_timeout(3000)
    new = [u for u in usable if u not in before]
    later = [u for u in seen if u not in before and u not in usable]
    files = {
        u.split("/static/")[-1]: gz(u) for u in new if "/static/" in u and u.split("?")[0].endswith((".js", ".css"))
    }
    lf = {
        u.split("/static/")[-1]: gz(u) for u in later if "/static/" in u and u.split("?")[0].endswith((".js", ".css"))
    }
    return {
        "ms": ms,
        "kb_gz": round(sum(files.values()) / 1024, 1),
        "files": files,
        "after_usable_kb_gz": round(sum(lf.values()) / 1024, 1),
        "after_usable": lf,
    }


out = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    cdp.send("Network.enable")
    cdp.send("Network.setCacheDisabled", {"cacheDisabled": False})
    cdp.send(
        "Network.emulateNetworkConditions",
        {"offline": False, "latency": 150, "downloadThroughput": 2e5, "uploadThroughput": 93750},
    )
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    seen = []
    pg.on("request", lambda r: seen.append(r.url))

    def login_cold():
        pg.goto(BASE + "/login", wait_until="commit", timeout=90000)
        pg.wait_for_selector('[data-testid="login-email-input"]:not([disabled])', timeout=90000)

    out["login_cold"] = phase(pg, seen, login_cold)
    if os.environ.get("FL_LOGIN_ONLY"):
        print(json.dumps(out["login_cold"]["files"]))
        sys.exit(0)

    def home_first():
        pg.fill('[data-testid="login-email-input"]', os.environ.get("KKT_EMAIL", "admin@kkt.in"))
        pg.fill('[data-testid="login-password-input"]', DEMO_PASSWORD)
        pg.keyboard.press("Enter")
        pg.wait_for_selector('[data-testid="home-page"], [data-testid="dashboard-page"]', timeout=90000)

    out["home_first"] = phase(pg, seen, home_first)

    def home_repeat():
        pg.reload()
        pg.wait_for_selector('[data-testid="home-page"], [data-testid="dashboard-page"]', timeout=90000)

    out["home_repeat"] = phase(pg, seen, home_repeat)
    b.close()
print(
    json.dumps(
        {
            k: {"ms": v["ms"], "kb_gz": v["kb_gz"], "n": len(v["files"]), "after_usable_kb_gz": v["after_usable_kb_gz"]}
            for k, v in out.items()
        }
    )
)
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
