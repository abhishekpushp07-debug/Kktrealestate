# 3D1 items 2,10 + set-price card layout: wizard step 1 set-price card at 1280, step 2 before/after split, held line; optional --book
from h import *
import sys

BOOK = "--book" in sys.argv
FLAT = next((a for a in sys.argv[1:] if a.startswith("OLV-")), "OLV-301")


async def pick(page, t, txt):
    await page.get_by_test_id(t + "-trigger").click()
    await page.wait_for_timeout(400)
    o = page.locator(f'[data-testid^="{t}-opt-"]').filter(has_text=txt).first
    await o.scroll_into_view_if_needed()
    try:
        await o.click(timeout=4000)
    except Exception:
        await o.dispatch_event("click")


async def body(page):
    import os

    if not os.path.exists("/tmp/3d1_cust_url"):
        await page.get_by_test_id("nav-customers").click()
        await page.wait_for_timeout(2000)
        nb = (
            page.get_by_role("link", name="New customer")
            .or_(page.get_by_role("button", name="New customer"))
            .first
        )
        await nb.click(timeout=30000)
        await page.get_by_test_id("cust-name").fill("tscheck-3d1-Cust", timeout=30000)
        await page.get_by_test_id("cust-phone").fill("9876003101")
        await page.get_by_test_id("customer-submit").click()
        await page.wait_for_timeout(3500)
        print("CUST URL", page.url, await toasts(page))
        open("/tmp/3d1_cust_url", "w").write(page.url)
    cid = open("/tmp/3d1_cust_url").read().rstrip("/").split("/")[-1].split("?")[0]
    await page.goto(BASE + f"/bookings/new?customer_id={cid}")
    await page.get_by_test_id("wiz-project-trigger").wait_for(timeout=30000)
    await page.wait_for_timeout(1500)
    await pick(page, "wiz-project", "tscheck-3d1-Project")
    await page.wait_for_timeout(1000)
    if "Olive" not in await page.get_by_test_id("wiz-block-trigger").inner_text():
        await pick(page, "wiz-block", "tscheck-3d1-Olive")
    await page.wait_for_timeout(2500)
    await page.get_by_test_id(f"wiz-flat-{FLAT}").click()
    await page.wait_for_timeout(3000)
    sp = page.get_by_test_id("wiz-set-price")
    if await sp.count():
        await sp.scroll_into_view_if_needed()
        info = await sp.evaluate(
            """e => { const r=e.getBoundingClientRect(); const ins=[...e.querySelectorAll('input,button')].map(i=>{const b=i.getBoundingClientRect(); return (i.dataset.testid||i.tagName)+':'+Math.round(b.left)+','+Math.round(b.top)+' w'+Math.round(b.width)}); return {w:Math.round(r.width), h:Math.round(r.height), sw:e.scrollWidth, cw:e.clientWidth, ins}; }"""
        )
        print("SET-PRICE CARD:", info)
        await sp.screenshot(
            path=SHOTS + "/b1-set-price-card.jpg", quality=40, type="jpeg"
        )
        await page.get_by_test_id("fc-flat-amount").fill("10000000")
        await page.get_by_test_id("fc-save").click()
        await page.wait_for_timeout(3000)
        print("TOASTS", await toasts(page))
    await page.get_by_test_id("wiz-next").click(timeout=20000)
    await page.wait_for_timeout(3000)
    w = page.get_by_test_id("wiz-next-why")
    summ = page.get_by_test_id("wiz-summary")
    print("BEFORE SPLIT WHY:", await w.inner_text() if await w.count() else "none")
    print(
        "BEFORE SPLIT wiz-fill-split count:",
        await page.get_by_test_id("wiz-fill-split").count(),
        "texts:",
        await page.get_by_test_id("wiz-fill-split").all_inner_texts(),
    )
    st = (await summ.inner_text()).replace("\n", " | ")
    print("BEFORE SPLIT SUMMARY:", st)
    print("  '₹0' in summary:", "₹0" in st, "| '—' in summary:", "—" in st)
    print("next disabled:", await page.get_by_test_id("wiz-next").is_disabled())
    await shot(page, "b2-step2-before-split")
    p5 = page.locator('input[data-testid="price-p5"]').first
    await p5.fill("6000000")
    await p5.press("Tab")
    await page.wait_for_timeout(1500)
    if await page.get_by_test_id("wiz-plan-trigger").count():
        pt = await page.get_by_test_id("wiz-plan-trigger").inner_text()
        if "CLP" not in pt:
            await pick(page, "wiz-plan", "tscheck-3d1-CLP")
    await page.wait_for_timeout(3000)
    print(
        "ACCOUNT",
        await page.locator('input[data-testid="price-account"]').first.input_value(),
    )
    print(
        "AFTER SPLIT wiz-fill-split count:",
        await page.get_by_test_id("wiz-fill-split").count(),
    )
    print("AFTER SPLIT SUMMARY:", (await summ.inner_text()).replace("\n", " | "))
    print("AFTER WHY:", await w.inner_text() if await w.count() else "none")
    sch = page.get_by_test_id("schedule-preview")
    if await sch.count():
        await sch.scroll_into_view_if_needed()
        rows = await sch.evaluate(
            "e => [...e.querySelectorAll('tbody tr')].map(r=>[...r.cells].map(c=>c.innerText).join(' | '))"
        )
        for r in rows:
            print("ROW:", r)
    h = page.get_by_test_id("schedule-preview-held")
    print("HELD (wizard):", await h.inner_text() if await h.count() else "NONE")
    await shot(page, "b3-step2-after-split")
    if not BOOK:
        if await page.get_by_test_id("wiz-discard").count():
            await page.get_by_test_id("wiz-discard").click()
            await page.wait_for_timeout(1000)
            print("discarded draft")
        return
    await page.get_by_test_id("wiz-next").click(timeout=15000)
    await page.wait_for_timeout(2500)
    n = 0
    while not await page.get_by_test_id("wiz-confirm").count() and n < 6:
        n += 1
        if await w.count():
            print("WHY:", await w.inner_text())
        await page.get_by_test_id("wiz-next").click(timeout=15000)
        await page.wait_for_timeout(2500)
    h = page.get_by_test_id("schedule-preview-held")
    print("HELD (confirm):", await h.inner_text() if await h.count() else "NONE")
    await page.get_by_test_id("wiz-confirm").click()
    await page.wait_for_url("**/bookings/*-*", timeout=30000)
    await page.wait_for_timeout(5000)
    print("BOOKING URL", page.url, "TOASTS", await toasts(page))
    open(f"/tmp/3d1_booking_url_{FLAT}", "w").write(page.url)
    await shot(page, "b4-booking-page")


asyncio.run(run(body))
