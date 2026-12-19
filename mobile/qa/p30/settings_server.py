"""P30 (JRN-1164): Settings shows the server host, read-only. Owner phone on the Expo web build, 360 and 390 px."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import go, inside, run, text  # noqa: E402

CLIP = """() => [...document.querySelectorAll('[data-testid^="settings-row-"]')].map(e => { const r = e.getBoundingClientRect();
  return [e.getAttribute('data-testid'), e.innerText.replace(/\\n/g, ' | '), Math.round(r.width), Math.round(r.height),
          e.scrollWidth > e.clientWidth + 2, r.right <= innerWidth + 1, e.getAttribute('tabindex')]; })"""


async def main():
    out = {}
    async with inside("owner", width=390) as pg:
        for w in (360, 390):
            await pg.set_viewport_size({"width": w, "height": 844})
            await go(pg, "/settings", "settings-row-5")
            await pg.wait_for_timeout(1500)
            out[w] = {"server": await text(pg, "settings-row-5-value"), "version": await text(pg, "settings-row-4-value"), "rows": await pg.evaluate(CLIP)}
            await pg.screenshot(path=f"/app/mobile/qa/p30/settings_server_{w}.jpeg", quality=60, type="jpeg")
    json.dump(out, open("/app/mobile/qa/p30/settings_server.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


run(main())
