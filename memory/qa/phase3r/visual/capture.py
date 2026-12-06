"""3R evidence: PNG + webm of the hub and Universal in both themes, a Chrome trace, long tasks, fps (1x and 4x CPU),
contrast of tabs/KPIs, and a book PDF rendered to PNG. Usage: python capture.py (reads REACT_APP_BACKEND_URL)."""

import asyncio
import json
import os
import time

import requests
from playwright.async_api import async_playwright

OUT = os.path.dirname(os.path.abspath(__file__))
URL = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]
EMAIL, PW = "admin@kkt.in", os.environ.get("TEST_PASSWORD", "Kkt@12345")

LT = """window.__lt = []; try { new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(
  {d: Math.round(e.duration), t: Math.round(e.startTime)}))).observe({type: 'longtask', buffered: true}); } catch (e) {}"""
FPS = """(ms) => new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++;
  if (performance.now() - t0 < ms) requestAnimationFrame(f); else r(n * 1000 / (performance.now() - t0)); };
  requestAnimationFrame(f); })"""
CONTRAST = """() => {
  const rgb = s => { const m = s.match(/[\\d.]+/g) || [0,0,0,0]; return [+m[0], +m[1], +m[2], m[3] === undefined ? 1 : +m[3]]; };
  const lum = ([r,g,b]) => { const c = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b); };
  const bgOf = el => { const layers = []; for (let e = el; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor);
      if (c[3] > 0) layers.push(c); if (c[3] >= 1) break; }
    let out = [255,255,255]; const night = document.documentElement.dataset.theme === 'night'; if (night) out = [5,7,12];
    for (const c of layers.reverse()) out = out.map((v, i) => v * (1 - c[3]) + c[i] * c[3]); return out; };
  const ratio = el => { const fg = rgb(getComputedStyle(el).color);
    const bg = el.closest('.r3-oneclick') ? [20, 33, 61] : bgOf(el); /* the one-click card is a gradient image: its middle stop */ const a = lum(fg) + 0.05, b = lum(bg) + 0.05;
    return Math.round(Math.max(a, b) / Math.min(a, b) * 100) / 100; };
  const pick = (sel, name) => { const el = document.querySelector(sel); return el ? {[name]: ratio(el)} : {}; };
  return Object.assign({},
    pick('.r-royal .u-chip:not([data-on="true"]), .r-royal .u-step:not([data-on="true"])', 'tab_unselected'),
    pick('.r-royal .u-chip[data-on="true"], .r-royal .u-step[data-on="true"]', 'tab_selected'),
    pick('.r-royal .u-seg > button', 'segmented'),
    pick('.r-royal .u-kpi b, .r-royal .u-kpi strong, .r-royal .u-kpi .tabular', 'kpi_value'),
    pick('.r-royal .u-kpi span, .r-royal .u-kpi small', 'kpi_label'),
    pick('.r-royal .e-rtile .e-rname', 'hub_tile'),
    pick('.r-royal .r3-oneclick b', 'one_click'));
}"""


async def run():
    res = {}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for theme in ("day", "night"):
            ctx = await br.new_context(viewport={"width": 1440, "height": 900}, record_video_dir=OUT,
                                       record_video_size={"width": 1440, "height": 900})  # fmt: skip
            await ctx.add_init_script(
                f"localStorage.setItem('kkt:theme', '{theme}'); {LT}"
            )
            pg = await ctx.new_page()
            await pg.goto(URL + "/login")
            await pg.fill("input[type=email]", EMAIL)
            await pg.fill("input[type=password]", PW)
            await pg.keyboard.press("Enter")
            await pg.wait_for_url("**/dashboard", timeout=60000)
            r = res[theme] = {}
            if theme == "day":
                await br.start_tracing(
                    page=pg, path=f"{OUT}/trace_universal_day.json", screenshots=False
                )
            for name, path, sel in (
                ("hub", "/reports", "reports-hub"),
                ("universal", "/reports/universal", "universal-page"),
            ):
                await pg.goto(URL + path)
                await pg.wait_for_selector(f"[data-testid={sel}]", timeout=60000)
                await pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                await pg.wait_for_timeout(3500)
                await pg.screenshot(path=f"{OUT}/{name}_{theme}.png")
                await pg.evaluate("window.__lt = []")
                fps = await pg.evaluate(FPS, 5000)
                lt = await pg.evaluate("window.__lt")
                r[name] = {"fps_1x": round(fps, 1), "long_tasks_over_50ms_idle": [x for x in lt if x["d"] > 50],
                           "contrast": await pg.evaluate(CONTRAST)}  # fmt: skip
                cdp = await ctx.new_cdp_session(pg)
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                r[name]["fps_4x"] = round(await pg.evaluate(FPS, 5000), 1)
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
            if theme == "day":
                await br.stop_tracing()
            vid = pg.video
            await ctx.close()
            os.replace(await vid.path(), f"{OUT}/reports_{theme}.webm")
        await br.close()
    # the book: one PDF built on the preview, pages rendered to PNG
    tok = requests.post(
        f"{URL}/api/auth/login", json={"email": EMAIL, "password": PW}, timeout=30
    ).json()
    h = {"Authorization": f"Bearer {tok.get('access_token') or tok.get('token')}"}
    j = requests.post(f"{URL}/api/universal/books", json={"preset": "finance", "format": "pdf", "filters": {}}, headers=h,
                      timeout=60).json()  # fmt: skip
    end = time.time() + 240
    while j.get("status") == "running" and time.time() < end:
        time.sleep(1)
        j = requests.get(
            f"{URL}/api/universal/books/{j['id']}", headers=h, timeout=30
        ).json()
    pdf = requests.get(
        f"{URL}/api/universal/books/{j['id']}/file", headers=h, timeout=120
    ).content
    open(f"{OUT}/book.pdf", "wb").write(pdf)
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(f"{OUT}/book.pdf")
    for i in (0, 1, 2):
        if i < len(doc):
            doc[i].render(scale=1.6).to_pil().save(f"{OUT}/book_page{i + 1}.png")
            doc[i].render(scale=1.6, grayscale=True).to_pil().save(
                f"{OUT}/book_page{i + 1}_bw.png"
            )
    res["book"] = {"status": j.get("status"), "pages": len(doc), "bytes": len(pdf), "rupee": "₹" in "".join(
        doc[k].get_textpage().get_text_range() for k in range(len(doc)))}  # fmt: skip
    json.dump(res, open(f"{OUT}/metrics.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


asyncio.run(run())
