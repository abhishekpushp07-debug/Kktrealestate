"""5S: time one screen on the phone profile (Fast 4G + 4x CPU): navigation → selector visible → network quiet.
python tools/lab/screen_time.py <base> <path> <ready_selector> [runs]"""

import os
import sys
import time

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _env import DEMO_PASSWORD  # noqa: E402

BASE, PATH, SEL = sys.argv[1].rstrip("/"), sys.argv[2], sys.argv[3]
RUNS = int(sys.argv[4]) if len(sys.argv) > 4 else 3
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    cdp.send("Network.enable")
    cdp.send(
        "Network.emulateNetworkConditions",
        {"offline": False, "latency": 150, "downloadThroughput": 2e5, "uploadThroughput": 93750},
    )
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    pg.goto(BASE + "/login")
    pg.fill('[data-testid="login-email-input"]', os.environ.get("KKT_EMAIL", "admin@kkt.in"))
    pg.fill('[data-testid="login-password-input"]', DEMO_PASSWORD)
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(6000)
    out = []
    for i in range(RUNS):
        pg.evaluate("() => { history.pushState({}, '', '/'); dispatchEvent(new PopStateEvent('popstate')) }")
        pg.wait_for_timeout(2500)
        t0 = time.perf_counter()
        pg.evaluate("p => { history.pushState({}, '', p); dispatchEvent(new PopStateEvent('popstate')) }", PATH)
        pg.wait_for_selector(SEL, timeout=60000)
        vis = (time.perf_counter() - t0) * 1000
        lt = pg.evaluate("() => new Promise(r => { let n=0; const o=new PerformanceObserver(l=>{n+=l.getEntries().reduce((a,e)=>a+e.duration,0)}); "
                         "o.observe({type:'longtask', buffered:false}); setTimeout(()=>{o.disconnect(); r(n)}, 1500) })")  # fmt: skip
        out.append((round(vis), round(lt)))
        print(f"run {i + 1}: {PATH} ready {round(vis)} ms; long tasks in the next 1.5 s: {round(lt)} ms", flush=True)
    b.close()
