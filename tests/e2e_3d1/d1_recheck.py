# 3D1 recheck: Structure after stages/booking + step-1 set-price card layout at 1280 (OLV-302, no save)
from h import *


async def pick(page, t, txt):
    await page.get_by_test_id(t + "-trigger").click()
    await page.wait_for_timeout(400)
    o = page.locator(f'[data-testid^="{t}-opt-"]').filter(has_text=txt).first
    try:
        await o.click(timeout=4000)
    except Exception:
        await o.dispatch_event("click")


async def body(page):
    pid = open("/tmp/3d1_project_url").read().split("/projects/")[1].split("?")[0]
    await page.goto(BASE + f"/projects/{pid}?tab=structure")
    await page.wait_for_timeout(4000)
    print("TOWER LINE:", await page.get_by_test_id("structure-plans-OLV").inner_text())
    print(
        "WHATS-LEFT:",
        (await page.get_by_test_id("structure-whats-left").inner_text()).replace(
            "\n", " | "
        ),
    )
    print(
        "CHIP 301:",
        (await page.get_by_test_id("flat-chip-OLV-301").inner_text()).replace(
            "\n", " / "
        ),
    )
    cid = open("/tmp/3d1_cust_url").read().strip().rstrip("/").split("/")[-1]
    await page.goto(BASE + f"/bookings/new?customer_id={cid}")
    await page.get_by_test_id("wiz-project-trigger").wait_for(timeout=30000)
    await page.wait_for_timeout(1500)
    await pick(page, "wiz-project", "tscheck-3d1-Project")
    await page.wait_for_timeout(1000)
    if "Olive" not in await page.get_by_test_id("wiz-block-trigger").inner_text():
        await pick(page, "wiz-block", "tscheck-3d1-Olive")
    await page.wait_for_timeout(2500)
    await page.get_by_test_id("wiz-flat-OLV-302").click()
    await page.wait_for_timeout(3000)
    sp = page.get_by_test_id("wiz-set-price")
    await sp.scroll_into_view_if_needed()
    await page.wait_for_timeout(500)
    await shot(page, "d1-step1-set-price-1280")
    print(
        "doc scrollWidth:", await page.evaluate("document.documentElement.scrollWidth")
    )
    if await page.get_by_test_id("wiz-discard").count():
        await page.get_by_test_id("wiz-discard").click()
        await page.wait_for_timeout(800)
        print("discarded draft")


asyncio.run(run(body))
