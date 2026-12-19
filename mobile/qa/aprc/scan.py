"""AP-RC scan (read-only): every catalog report × level on the Expo web build.
  python3 scan.py <tag> <width> <light|dark> <normal|large> [all|fin-1]
Per report/level, it records:
  - every result card's title and figures (testID `<row>-<key>`; the full figure = aria-label, else the text) and the
    totals tiles: before/after twins (Q-1714 / JRN-1194);
  - "✓ Matches website";
  - after the change, the squeeze scan (Q-1713): any text in a card or tile that is cut (scrollWidth > clientWidth),
    ellipsised / line-clamped, a body text < 14 px, a figure < 16 px, or a page wider than the screen.
→ qa/aprc/scan_<tag>_<w>_<scheme>_<size>.json (+ a screenshot per report/level at the deepest level).
"""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

APP = "http://localhost:3001"
OUT = "/app/mobile/qa/aprc"
TAG, W, SCHEME, SIZE = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
ONLY = sys.argv[5] if len(sys.argv) > 5 else "all"

CAPTURE = r"""() => {
  const out = { rows: {}, totals: {}, matches: document.querySelector('[data-testid="report-matches"]')?.innerText ?? null };
  for (const r of document.querySelectorAll('[data-testid^="report-row-"],[data-testid^="report-pick-"]')) {
    const id = r.getAttribute('data-testid'); if (!/^report-(row|pick)-\d+$/.test(id)) continue;
    const figs = {};
    r.querySelectorAll(`[data-testid^="${id}-"]`).forEach(f => { const k = f.getAttribute('data-testid').slice(id.length + 1);
      if (k.endsWith('-hold') || k.startsWith('seg-')) return; figs[k] = f.getAttribute('aria-label') || f.innerText; });
    out.rows[id] = { title: (r.innerText || '').split('\n')[0].trim(), figs };
  }
  document.querySelectorAll('[data-testid^="report-total-"][data-testid$="-value"]').forEach(f =>
    out.totals[f.getAttribute('data-testid')] = f.getAttribute('aria-label') || f.innerText);
  return out;
}"""
SQUEEZE = r"""() => {
  const bad = [], vw = innerWidth;
  const cards = [...document.querySelectorAll('[data-testid^="report-row-"],[data-testid^="report-pick-"],[data-testid^="report-total-"]')]
    .filter(e => /^report-(row|pick)-\d+$|^report-total-[^-]+(-[^v][^-]*)*$/.test(e.getAttribute('data-testid')) && !e.getAttribute('data-testid').endsWith('-value'));
  for (const c of cards) {
    const cid = c.getAttribute('data-testid');
    const r0 = c.getBoundingClientRect(); if (r0.right > vw + 1) bad.push([cid, 'card wider than the screen', Math.round(r0.right)]);
    const walker = document.createTreeWalker(c, NodeFilter.SHOW_TEXT);
    const seen = new Set();
    while (walker.nextNode()) {
      const el = walker.currentNode.parentElement; if (!el || seen.has(el) || !walker.currentNode.nodeValue.trim()) continue; seen.add(el);
      const s = getComputedStyle(el), fs = parseFloat(s.fontSize), t = el.innerText.trim().slice(0, 40);
      const tid = el.getAttribute('data-testid') || el.closest('[data-testid]')?.getAttribute('data-testid') || '';
      const isFig = /^report-(row|pick)-\d+-.+|^report-total-.+-value$/.test(el.getAttribute('data-testid') || '') && !/-seg-/.test(el.getAttribute('data-testid') || '');
      if (el.scrollWidth > el.clientWidth + 1 && s.overflow !== 'visible') bad.push([cid, 'cut', t, el.scrollWidth, el.clientWidth]);
      if (s.textOverflow === 'ellipsis' || (s.webkitLineClamp && s.webkitLineClamp !== 'none')) bad.push([cid, 'ellipsis/clamp', t]);
      if (isFig && fs < 16) bad.push([cid, 'figure < 16', t, fs]);
      else if (!isFig && fs < 14 && !/›/.test(t)) bad.push([cid, 'text < 14', t, fs]);
      const r = el.getBoundingClientRect(); if (r.right > Math.min(vw, r0.right) + 1) bad.push([cid, 'text past the card', t]);
    }
  }
  return { bad, overflow: document.documentElement.scrollWidth > vw + 1 };
}"""


async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": W, "height": 844}, color_scheme=SCHEME)
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});"
                                  f"localStorage.setItem('theme_pref', {json.dumps(json.dumps(SCHEME))});"
                                  f"localStorage.setItem('text_size', {json.dumps(json.dumps(SIZE))});")
        pg = await ctx.new_page()
        await pg.goto(APP + "/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await pg.wait_for_timeout(800)
        await hold_open(pg)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
        await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
        s, cat, _ = kit.app("GET", "/catalog")
        reps = [r for r in cat["reports"] if ONLY == "all" or r["id"] in ONLY.split(",")]
        for r in reps:
            for lv in r.get("levels") or ["company"]:
                k = f"{r['id']}/{lv}"
                try:
                    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", f"/report/{r['id']}")
                    await pg.wait_for_selector('[data-testid="report-header"]', timeout=40000)
                    await pg.wait_for_timeout(1500)
                    seg = await pg.query_selector(f'[data-testid="report-level-{lv}"]')
                    if seg:
                        await seg.click()
                    await pg.wait_for_timeout(3500)
                    got = {"rows": {}, "totals": {}, "bad": [], "overflow": False}
                    for i in range(8 if lv in ("flat", "customer") or r["id"] == "history" else 4):  # the list is virtualised: scroll to render more cards, union by testID
                        c = await pg.evaluate(CAPTURE)
                        got["rows"].update(c["rows"]); got["totals"].update(c["totals"]); got["matches"] = c["matches"]
                        if TAG != "before":
                            q = await pg.evaluate(SQUEEZE)
                            got["bad"] += [x for x in q["bad"] if x not in got["bad"]]
                            got["overflow"] |= q["overflow"]
                        if i == 0 and (lv == (r.get("levels") or ["company"])[-1] or k == "fin-1/tower"):
                            await pg.evaluate("""() => { const c = [...document.querySelectorAll('[data-testid^="report-row-"],[data-testid^="report-pick-"]')].find(e => /^report-(row|pick)-\\d+$/.test(e.getAttribute('data-testid')));
                              if (c) c.scrollIntoView({block: 'start'}); }""")
                            await pg.wait_for_timeout(900)
                            await pg.screenshot(path=f"{OUT}/{TAG}_{W}_{SCHEME}_{SIZE}_{r['id']}_{lv}.jpg", type="jpeg", quality=55)
                        await pg.mouse.move(W / 2, 600)
                        await pg.mouse.wheel(0, 700)
                        await pg.wait_for_timeout(700)
                    res[k] = got
                except Exception as e:  # noqa: BLE001
                    res[k] = {"error": str(e)[:200]}
                print(k, len(res[k].get("rows", {})), len(res[k].get("bad", [])), flush=True)
        await b.close()
    json.dump(res, open(f"{OUT}/scan_{TAG}_{W}_{SCHEME}_{SIZE}.json", "w"), indent=1)


asyncio.run(main())
