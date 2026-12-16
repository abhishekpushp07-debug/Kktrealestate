# 3D1 retest: Agreement card held label + schedule-held on Bills & Receipts
from h import *


async def body(page):
    await page.goto(open("/tmp/3d1_booking_url_OLV-301").read())
    await page.get_by_test_id("booking-tabs").wait_for(timeout=40000)
    await page.wait_for_timeout(4000)
    await page.mouse.wheel(0, 3000)
    await page.wait_for_timeout(2500)
    print("agreement tids:", await tids(page, "main", "agree"))
    m = await page.locator("main").inner_text()
    import re

    print(
        "HELD mentions:", re.findall(r"[^\n]{0,40}[Hh]eld[^\n]{0,60}\n?[^\n]{0,40}", m)
    )
    lab = page.get_by_text("Held now (stages reached)")
    if await lab.count():
        await lab.first.scroll_into_view_if_needed()
        await shot(page, "r65-agreement-card")
    await page.get_by_role("tab", name="Bills & Receipts").first.click()
    await page.wait_for_timeout(4000)
    h = page.get_by_test_id("schedule-held")
    print("SCHEDULE-HELD:", await h.inner_text() if await h.count() else "NONE")
    if await h.count():
        await h.scroll_into_view_if_needed()
        await shot(page, "r65-schedule-held")


asyncio.run(run(body))
