"""AP-Q5 item 1 (JRN-1158): Home at 360/390/412 px — every element the e2e audit counts as interactive
(role=button, button, a[href], input, tabindex=0) or anything 29 px tall or shorter that is focusable, with its size,
testID, role, label and nearest named ancestor. Read-only."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import go, inside, run, shot  # noqa: E402

AUDIT = """() => {
  const W = innerWidth, out = [];
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && r.bottom > 0 && r.top < innerHeight; };
  const anc = e => { for (let p = e.parentElement; p; p = p.parentElement) if (p.getAttribute('data-testid')) return p.getAttribute('data-testid'); return null; };
  for (const e of document.querySelectorAll('[role=button],button,a[href],input,[tabindex="0"]')) {
    if (!vis(e) || e.closest('[aria-hidden=true]')) continue;
    const r = e.getBoundingClientRect();
    out.push({ tag: e.tagName, testid: e.getAttribute('data-testid'), role: e.getAttribute('role'), tabindex: e.getAttribute('tabindex'),
      label: e.getAttribute('aria-label'), text: (e.innerText || '').trim().slice(0, 40), w: Math.round(r.width), h: Math.round(r.height),
      small: (r.height < 43.5 || r.width < 43.5) && e.tagName !== 'INPUT', ancestor: anc(e), html: e.outerHTML.slice(0, 160) });
  }
  return out;
}"""


async def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "before"
    res = {}
    async with inside("owner", width=390) as pg:
        for w in (360, 390, 412):
            await pg.set_viewport_size({"width": w, "height": 800})
            await go(pg, "/home", "home-cards")
            await pg.wait_for_timeout(2500)
            items = await pg.evaluate(AUDIT)
            res[w] = {"holds": [x for x in items if (x["testid"] or "").endswith("-hold")],
                      "figures": await pg.evaluate("""() => [...document.querySelectorAll('[data-testid$="-figure"]')].map(e => {
                        const r = e.getBoundingClientRect(); return [e.getAttribute('data-testid'), Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; })"""),
                      "small": [x for x in items if x["small"]], "unnamed": [x for x in items if not x["testid"]], "count": len(items)}
            if w == 390:
                await shot(pg, f"../apq5/home_390_{tag}")
    json.dump(res, open(f"/app/mobile/qa/apq5/home_probe_{tag}.json", "w"), indent=1)
    for w, v in res.items():
        print(w, "count", v["count"], "small", json.dumps(v["small"], indent=0)[:3000], "unnamed", len(v["unnamed"]))


run(main())
