"""AP-Q5 items 2 + 3 (JRN-1159…1162) on the Expo web build, Owner phone, read-only: the wizard is opened by a direct
link and stays on step 1 (Who). Nothing is picked, Next / Confirm are never pressed, no write is sent.
  python3 search.py <tag> [runs]
Per run:
  - header: book-header-title on the direct link (JRN-1162);
  - JRN-1159: "ZZ App Test" typed at human speed (150 ms a key) → ms from the last keydown (page clock) to a list that
    holds only "ZZ App Test" names (Q-1701), and the customer-search requests in flight at once (Q-1702);
  - JRN-1160: "ZZ", wait for it to fly, then quickly "ZZ App Test 7" (40 ms a key). The browser holds the "ZZ" answer
    back 1.5 s (a slow answer, changed in the browser only) so it lands AFTER the newer one was asked: the list must
    end as ZZ App Test 7 only, never replaced by the older answer;
  - JRN-1161: "Qqqq Zzzz" → the empty words.
"""
import asyncio
import json
import re
import sys
import time

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import go, inside, run, shot, text  # noqa: E402

FLAT = "fae3cd2d-1831-4da1-be4e-5b8ea3333b6e"  # C-1102, Available
FIELD = '[data-testid="book-who-search"]'
ONLY = """(want) => { const h = [...document.querySelectorAll('[data-testid^="book-who-hit-"]')];
  return h.length > 0 && h.every(e => e.innerText.split('\\n')[0].includes(want)) ? performance.now() : false; }"""
NAMES = """() => [...document.querySelectorAll('[data-testid^="book-who-hit-"]')].map(e => e.innerText.split('\\n')[0])"""
TAG = sys.argv[1] if len(sys.argv) > 1 else "after"
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
SLOW = re.compile(r"/owner-app/v1/sales/customers\?(q|search)=ZZ&")
WAIT = 8000 if TAG == "before" else 30000


class Net:
    """Customer-search requests: in flight at once, each one's url and times."""

    def __init__(self, pg):
        self.now = self.max = 0
        self.log = []
        pg.on("request", self.start)
        pg.on("requestfinished", self.end)
        pg.on("requestfailed", self.end)

    @staticmethod
    def mine(r):
        return "/owner-app/v1/sales/customers?" in r.url

    def start(self, r):
        if self.mine(r):
            self.now += 1
            self.max = max(self.max, self.now)
            self.log.append({"url": r.url.split("/owner-app/v1")[1], "t": round(time.monotonic(), 3), "in_flight": self.now})

    def end(self, r):
        if self.mine(r):
            self.now -= 1
            for x in self.log:
                if x["url"] == r.url.split("/owner-app/v1")[1] and "done" not in x:
                    x["done"] = round(time.monotonic(), 3)
                    x["ms"] = round((x["done"] - x["t"]) * 1000)
                    break

    def reset(self):
        self.max = self.now
        self.log = []


async def typed(pg, s, delay):
    await pg.click(FIELD)
    await pg.locator(FIELD).press_sequentially(s, delay=delay)
    return await pg.evaluate("() => window.__lastKey")


async def clear(pg):
    await pg.fill(FIELD, "")
    await pg.wait_for_timeout(1200)


async def one(pg, net, i):
    r = {}
    await go(pg, "/home", "home-cards")
    await pg.wait_for_timeout(800)
    await go(pg, f"/book/{FLAT}", "book-who-search")
    await pg.evaluate("() => document.addEventListener('keydown', () => { window.__lastKey = performance.now(); }, true)")
    await pg.wait_for_timeout(2000)
    r["header"] = await text(pg, "book-header-title")
    # JRN-1159 / Q-1701 / Q-1702
    net.reset()
    last = await typed(pg, "ZZ App Test", 150)
    try:
        h = await pg.wait_for_function(ONLY, arg="ZZ App Test", timeout=WAIT, polling="raf")
        r["ms_after_last_key"] = round(await h.json_value() - last)
    except Exception:
        r["ms_after_last_key"] = None
    await pg.wait_for_timeout(1000)
    r["names"] = await pg.evaluate(NAMES)
    r["filter_ok"] = bool(r["names"]) and all("ZZ App Test" in n for n in r["names"])
    r["max_in_flight"] = net.max
    r["requests"] = net.log
    if i == 0:
        await shot(pg, f"../apq5/search_{TAG}_zz_app_test")
    # JRN-1160: an older (slow) answer never replaces the newer one
    await clear(pg)
    net.reset()

    async def slow(route):
        await asyncio.sleep(1.5)
        await route.continue_()

    await pg.route(SLOW, slow)
    await typed(pg, "ZZ", 150)
    await pg.wait_for_timeout(700)  # the "ZZ" search is now in flight (held back by the browser)
    await pg.locator(FIELD).press_sequentially(" App Test 7", delay=40)
    seen = []
    for _ in range(16):  # 4 s: every list the person sees
        seen.append(await pg.evaluate(NAMES))
        await pg.wait_for_timeout(250)
    await pg.unroute(SLOW)
    r["stale_final"] = seen[-1]
    r["stale_ok"] = seen[-1] == ["ZZ App Test 7"]
    # once the newest list showed, no later list differs (the slow "ZZ" answer never comes back on top)
    first = next((k for k, v in enumerate(seen) if v == ["ZZ App Test 7"]), None)
    r["stale_never_replaced"] = first is not None and all(v == ["ZZ App Test 7"] for v in seen[first:])
    r["stale_max_in_flight"] = net.max
    r["stale_requests"] = net.log
    if i == 0:
        await shot(pg, f"../apq5/search_{TAG}_stale")
    # JRN-1161
    await clear(pg)
    await typed(pg, "Qqqq Zzzz", 150)
    await pg.wait_for_timeout(2500)
    r["nobody_names"] = await pg.evaluate(NAMES)
    r["nobody_text"] = await text(pg, "book-who-empty")
    if i == 0:
        await shot(pg, f"../apq5/search_{TAG}_nobody")
    await clear(pg)
    return r


async def main():
    out = {"tag": TAG, "runs": []}
    posts = []
    async with inside("owner", width=390) as pg:
        pg.on("request", lambda q: q.method in ("POST", "PATCH", "PUT", "DELETE") and "/unlock" not in q.url and posts.append(q.url))
        net = Net(pg)
        await shot(pg, f"../apq5/search_{TAG}_inside")
        for i in range(RUNS):
            out["runs"].append(await one(pg, net, i))
            print(i, json.dumps({k: v for k, v in out["runs"][-1].items() if "requests" not in k}))
        await go(pg, f"/book/{FLAT}", "book-who-search")
        await pg.wait_for_timeout(1500)
        await shot(pg, f"../apq5/header_{TAG}_direct_link")
    out["writes_sent"] = [p for p in posts if "/sales/flats/" not in p or "/price" not in p]  # the price POST is a read
    json.dump(out, open(f"/app/mobile/qa/apq5/search_{TAG}.json", "w"), indent=1)


run(main())
