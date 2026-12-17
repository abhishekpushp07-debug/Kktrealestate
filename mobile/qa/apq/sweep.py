"""AP-Q3 sweep (Q-1678, JRN-1116): every screen and sheet at 360 / 390 / 412 px, read-only.
Per view: page overflow, tap targets < 44 px, interactive elements without a testID, icon-only buttons without a
label, cut-off text (clipped without an ellipsis), body-text contrast < 4.5:1 (3:1 for large text) measured on the
screenshot's real pixels behind each text (the glass is translucent), console errors / warnings.
  python sweep.py [widths…] [--scheme light|dark] → qa/apq/sweep_<scheme>.json + sweep_<scheme>_<w>_<view>.jpeg"""
import asyncio
import io
import json
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import go, inside, kit  # noqa: E402

OUT = "/app/mobile/qa/apq"
T5, T6 = "ca638587-71f5-418e-8001-395935a4ca5d", "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2"
PID, BID, FLAT = "8e4ef80c-0ce8-4fe6-8c46-7b552afe0d8a", "21dca443-0913-4d8f-923f-c23959081b49", "fae3cd2d-1831-4da1-be4e-5b8ea3333b6e"

PROBE = r"""() => {
  const vw = innerWidth, vh = innerHeight, out = {overflow: document.documentElement.scrollWidth > vw + 1, small: [], noid: [], nolabel: [], clipped: [], texts: []};
  const vis = (el) => { const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && r.bottom > 0 && r.top < vh && r.right > 0 && r.left < vw; };
  const dim = (el) => { for (let e = el; e; e = e.parentElement) { if (parseFloat(getComputedStyle(e).opacity) < 0.95 || e.getAttribute('aria-disabled') === 'true') return true; } return false; };
  const onTop = (el, r) => { const t = document.elementFromPoint(Math.min(Math.max(r.left + r.width / 2, 0), vw - 1), Math.min(Math.max(r.top + r.height / 2, 0), vh - 1));
    return t && (t === el || el.contains(t) || t.contains(el)); };
  const name = (el) => el.getAttribute('data-testid') || (el.innerText || '').trim().slice(0, 24) || el.tagName;
  for (const el of document.querySelectorAll('[role=button],[tabindex="0"],a[href],input,textarea,[role=switch],[role=checkbox],[role=tab],[role=link]')) {
    if (!vis(el)) continue; const r = el.getBoundingClientRect(); if (!onTop(el, r)) continue;
    if (el.closest('[aria-hidden="true"]')) continue;
    // the hit area: LiquidSwitch adds hitSlop 8 on every side (not in the DOM box); a target nested in a bigger one
    // (a long-press figure inside its card) is reached through the outer one
    const slop = el.getAttribute('role') === 'switch' ? 16 : Number(el.getAttribute('data-slop') || 0);
    let outer = el.parentElement ? el.parentElement.closest('[role=button],[tabindex="0"]') : null, big = false;
    if (outer) { const o = outer.getBoundingClientRect(); big = o.width >= 43.5 && o.height >= 43.5; }
    if ((r.width + slop < 43.5 || r.height + slop < 43.5) && !dim(el) && !big) out.small.push([name(el), Math.round(r.width), Math.round(r.height)]);
    if (!el.getAttribute('data-testid') && !el.closest('[data-testid]')) out.noid.push(name(el));
    const txt = (el.innerText || '').trim(), lab = el.getAttribute('aria-label') || el.getAttribute('placeholder') || el.getAttribute('title');
    if (!txt && !lab && el.tagName !== 'INPUT' && el.tagName !== 'TEXTAREA') out.nolabel.push(name(el));
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const n = walker.currentNode; if (!n.nodeValue.trim()) continue; const el = n.parentElement; if (!el || seen.has(el)) continue; seen.add(el);
    if (!vis(el) || el.closest('[aria-hidden="true"]')) continue; const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    if (!onTop(el, r)) continue;
    const clip = el.scrollWidth > el.clientWidth + 1 && s.overflow !== 'visible' && s.textOverflow !== 'ellipsis';
    if (clip) out.clipped.push([el.innerText.slice(0, 30), el.scrollWidth, el.clientWidth]);
    if (r.left < 0 || r.right > vw || r.top < 0 || r.bottom > vh) continue;  // partly off screen (a scroll row's edge)
    out.texts.push({t: n.nodeValue.trim().slice(0, 40), x: r.left, y: r.top, w: r.width, h: r.height, c: s.color, fs: parseFloat(s.fontSize), fw: parseInt(s.fontWeight) || 400, dim: dim(el), input: ['INPUT', 'TEXTAREA'].includes(el.tagName)});
  }
  return out;
}"""


def rgb(c):
    v = [float(x) for x in c[c.index("(") + 1:c.index(")")].split(",")[:3]]
    return np.array(v)


def lum(a):
    a = a / 255.0
    a = np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def contrast(img, t):
    x0, y0 = max(int(t["x"]), 0), max(int(t["y"]), 0)
    x1, y1 = min(int(t["x"] + t["w"]), img.shape[1]), min(int(t["y"] + t["h"]), img.shape[0])
    if x1 - x0 < 3 or y1 - y0 < 3:
        return None
    px = img[y0:y1, x0:x1].reshape(-1, 3).astype(float)
    fg = rgb(t["c"])
    d = np.linalg.norm(px - fg, axis=1)
    bg = np.median(px[d >= np.quantile(d, 0.6)], axis=0)  # the pixels least like the ink = the background behind it
    lf, lb = lum(fg), lum(bg)
    return round((max(lf, lb) + 0.05) / (min(lf, lb) + 0.05), 2)


async def check(pg, view, w, scheme, res):
    await pg.wait_for_timeout(900)
    png = await pg.screenshot(type="png")
    await pg.screenshot(path=f"{OUT}/sweep_{scheme}_{w}_{view}.jpeg", type="jpeg", quality=45)
    p = await pg.evaluate(PROBE)
    img = np.array(Image.open(io.BytesIO(png)).convert("RGB"))
    low = []
    for t in p["texts"]:
        if t["dim"] or t["input"]:
            continue
        cr = contrast(img, t)
        need = 3.0 if t["fs"] >= 24 or (t["fs"] >= 18.66 and t["fw"] >= 700) else 4.5
        if cr is not None and cr < need:
            low.append([t["t"], cr, need])
    res[f"{w}/{view}"] = {"overflow": p["overflow"], "small": p["small"], "noid": p["noid"], "nolabel": p["nolabel"],
                          "clipped": p["clipped"], "low_contrast": low, "texts": len(p["texts"])}


async def sheet_close(pg):
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(700)


async def width_run(w, scheme, res, logs):
    async with inside("owner", width=w, height=800, scheme=scheme) as pg:
        pg.on("console", lambda m: m.type in ("error", "warning") and logs.append([w, m.type, m.text[:200], (m.location or {}).get("url", "")[-90:]]))
        pg.on("pageerror", lambda e: logs.append([w, "pageerror", str(e)[:200]]))
        V = [
            ("home", "/home", "home-header", None),
            ("folder_money", None, None, lambda: pg.click('[data-testid="home-folder-money"]')),
            ("report_fin1", "/report/fin-1", "report-header", None),
            ("sales_projects", "/sales", "sales-projects-screen", None),
            ("sales_towers", f"/sales/{PID}", "sales-towers-screen", None),
            ("sales_grid", f"/sales/tower/{BID}", "sales-grid-screen", None),
            ("flat_sheet", None, None, lambda: pg.click('[data-testid="sales-grid-flat-C-1102"]')),
            ("book_who", f"/book/{FLAT}", "book-who-search", None),
            ("bookings", "/bookings", "bookings-screen", None),
            ("booking_detail", f"/bookings/{T5}", "booking-actions-button", None),
            ("booking_lower", None, None, lambda: pg.eval_on_selector('[data-testid="booking-waivers"]', "e => e.scrollIntoView()")),
            ("actions_sheet", f"/bookings/{T6}", "booking-actions-button", lambda: pg.click('[data-testid="booking-actions-button"]')),
            ("pay", f"/pay/{T5}", "pay-screen", None),
            ("cheques", "/cheques", "cheques-screen", None),
            ("downloads", "/downloads", "downloads-screen", None),
            ("life_transfer", f"/life/{T6}?k=transfer", "life-review", None),
            ("life_cancel", f"/life/{T6}?k=cancel", "life-cancel-preview", None),
            ("life_waiver", f"/life/{T5}?k=waiver_request", "life-review", None),
            ("settings", "/settings", "settings-header", None),
            ("universal", "/universal", "universal-screen", None),
        ]
        for view, path, tid, act in V:
            try:
                if path:
                    await go(pg, path, tid)
                if act:
                    await act()
                await check(pg, view, w, scheme, res)
                if view in ("folder_money", "flat_sheet", "actions_sheet"):
                    await sheet_close(pg)
            except Exception as e:  # noqa: BLE001
                res[f"{w}/{view}"] = {"error": str(e)[:200]}
        # Present (from the flat card) and its cost sheet, then out
        try:
            await go(pg, f"/sales/tower/{BID}", "sales-grid-screen")
            await pg.click('[data-testid="sales-grid-flat-C-1102"]')
            await pg.wait_for_selector('[data-testid="sales-present-button"]', timeout=30000)
            await pg.click('[data-testid="sales-present-button"]')
            await pg.wait_for_selector('[data-testid="present-screen"]', timeout=30000)
            await check(pg, "present", w, scheme, res)
        except Exception as e:  # noqa: BLE001
            res[f"{w}/present"] = {"error": str(e)[:200]}


async def main(widths, scheme):
    res, logs = {}, []
    for w in widths:
        await width_run(w, scheme, res, logs)
    summary = {k: {x: len(v[x]) for x in ("small", "noid", "nolabel", "clipped", "low_contrast")} | {"overflow": v["overflow"]} if "error" not in v else v for k, v in res.items()}
    json.dump({"summary": summary, "detail": res, "console": logs}, open(f"{OUT}/sweep_{scheme}.json", "w"), indent=1)
    bad = {k: v for k, v in summary.items() if "error" in v or v["overflow"] or any(v[x] for x in ("small", "noid", "nolabel", "clipped", "low_contrast"))}
    print(json.dumps(bad, indent=0)[:3000])
    print("console", len(logs), logs[:8])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sch = "dark" if "--dark" in sys.argv else "light"
    asyncio.run(main([int(a) for a in args] or [360, 390, 412], sch))
