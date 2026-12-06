# 3D1 polish retest (iteration_65): BK page held line, Agreement card label, Combined + ledger Mode 'P5 mode'
from h import *

FLAT = "OLV-301"


async def tab(page, name):
    await (
        page.get_by_role("tab", name=name)
        .or_(page.get_by_role("button", name=name))
        .first.click()
    )
    await page.wait_for_timeout(3500)


async def body(page):
    bk = open(f"/tmp/3d1_booking_url_{FLAT}").read()
    await page.goto(bk)
    await page.get_by_test_id("booking-tabs").wait_for(timeout=40000)
    await page.wait_for_timeout(3000)
    main = await page.locator("main").inner_text()
    print("HEADER:", main[:200].replace("\n", " | "))
    ag = page.locator('[data-testid="agreement-card-label"]').first
    if await ag.count():
        card = ag.locator(
            "xpath=ancestor::section[1] | ancestor::div[contains(@class,'rounded')][1]"
        ).last
        t = (await card.inner_text()).replace("\n", " | ")
        print("AGREEMENT CARD:", t[:500])
        print(
            "  'Held now (stages reached)':",
            "Held now (stages reached)" in t.lower()
            or "held now (stages reached)" in t.lower(),
            "| old 'Held until agreement' label:",
            "held until agreement" in t.lower(),
        )
        await card.screenshot(
            path=SHOTS + "/r65-agreement-card.jpg", quality=40, type="jpeg"
        )
    else:
        print("AGREEMENT CARD: NONE")
    # Payment schedule tab
    tl = await page.get_by_role("tab").all_inner_texts()
    print("TABS:", tl)
    for n in ["Payment schedule", "Schedule"]:
        if any(n.lower() in x.lower() for x in tl):
            await tab(page, n)
            break
    h = page.get_by_test_id("schedule-held")
    print("SCHEDULE-HELD:", await h.inner_text() if await h.count() else "NONE")
    if await h.count():
        await h.scroll_into_view_if_needed()
    await shot(page, "r65-schedule-held")
    await tab(page, "Ledger")
    lt = await page.get_by_test_id("booking-ledger-tab").inner_text()
    bl = page.get_by_test_id("booking-ledgers")
    if await bl.count():
        ct = await bl.inner_text()
        rows = await bl.evaluate(
            "e => [...e.querySelectorAll('table tbody tr')].map(r=>r.innerText.replace(/\\n/g,' ').replace(/\\t/g,' | '))"
        )
        for r in rows:
            print("COMBINED/LEDGERS:", r)
        print("COMBINED has 'Cash':", "Cash" in ct, "| has 'P5 mode':", "P5 mode" in ct)
    else:
        print("booking-ledgers: NONE")
    rows = await page.eval_on_selector_all(
        '[data-testid="booking-ledger-tab"] table tbody tr',
        "els => els.map(e => e.innerText.replace(/\\n/g,' ').replace(/\\t/g,' | '))",
    )
    for r in rows:
        print("LEDGER-TAB ROW:", r)
    import re

    print(
        "LEDGER TAB word 'Cash' occurrences:", re.findall(r".{0,30}\bCash\b.{0,30}", lt)
    )
    await shot(page, "r65-ledger")


asyncio.run(run(body))
