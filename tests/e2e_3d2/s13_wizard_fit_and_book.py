# 3D3 retest: F3D-1 schedule-preview fit + split at 1280x800, then one booking (summary/confirm sanity) on OLV-302
from h import *
from s8_booking import pick  # noqa
import sys

BOOK = "--book" in sys.argv


async def body(page):
    cid = open("/tmp/3d2_cust_url").read().rstrip("/").split("/")[-1]
    await page.goto(BASE + f"/bookings/new?customer_id={cid}")
    await page.get_by_test_id("wiz-project-trigger").wait_for(timeout=30000)
    await page.wait_for_timeout(1500)
    print(
        "BUNDLE:",
        await page.evaluate(
            "() => [...document.scripts].map(s=>s.src).filter(s=>s.includes('main.'))"
        ),
    )
    await pick(page, "wiz-project", "tscheck-3d2-Project")
    await page.wait_for_timeout(1000)
    if "Olive" not in await page.get_by_test_id("wiz-block-trigger").inner_text():
        await pick(page, "wiz-block", "tscheck-3d2-Olive")
    await page.wait_for_timeout(2500)
    await page.get_by_test_id("wiz-flat-OLV-302").click()
    await page.wait_for_timeout(2500)
    if await page.get_by_test_id("wiz-set-price").count():
        print("set-price shown -> filling 1Cr")
        await page.get_by_test_id("fc-flat-amount").fill("10000000")
        await page.get_by_test_id("fc-save").click()
        await page.wait_for_timeout(3000)
    print(
        "SUMMARY step1:",
        (await page.get_by_test_id("wiz-summary").inner_text()).replace("\n", " | "),
    )
    await page.get_by_test_id("wiz-next").click(timeout=20000)
    await page.wait_for_timeout(2500)
    p5 = page.locator('input[data-testid="price-p5"]').first
    await p5.fill("6000000")
    await p5.press("Tab")
    await page.wait_for_timeout(1500)
    plan = page.get_by_test_id("wiz-plan")
    if await plan.count():
        tag = await plan.evaluate("e => e.tagName")
        print("PLAN el:", tag)
        if tag == "SELECT":
            cur = await plan.evaluate("e => e.options[e.selectedIndex]?.text")
            print("PLAN selected:", cur)
            if "CLP" not in (cur or ""):
                labels = await plan.evaluate("e => [...e.options].map(o=>o.text)")
                lab = [l for l in labels if "tscheck-3d2" in l][0]
                await plan.select_option(label=lab)
    await page.wait_for_timeout(3000)
    sp = page.get_by_test_id("schedule-preview")
    await sp.scroll_into_view_if_needed()
    await page.wait_for_timeout(500)
    m = await sp.evaluate("""e => { const c=e.parentElement.closest('.card')||e.parentElement; const cb=c.getBoundingClientRect();
        const ths=[...e.querySelectorAll('th')].map(t=>{const b=t.getBoundingClientRect(); return t.innerText+':'+Math.round(b.left)+'-'+Math.round(b.right)+(b.right>cb.right+1?' CUT':'')});
        return {cardScroll:c.scrollWidth, cardClient:c.clientWidth, tableW:e.scrollWidth, cardRight:Math.round(cb.right), winW:window.innerWidth, docScroll:document.documentElement.scrollWidth, ths}; }""")
    print("FIT:", m)
    print(
        "FIT PASS:",
        m["cardScroll"] <= m["cardClient"] and not any("CUT" in t for t in m["ths"]),
    )
    rows = await sp.evaluate(
        "e => [...e.querySelectorAll('tbody tr')].map(r=>[...r.cells].map(c=>c.innerText).join(' | '))"
    )
    for r in rows:
        print("ROW:", r)
    await shot(page, "13a-schedule-1280")
    await sp.screenshot(
        path=SHOTS + "/13b-schedule-element.jpg", quality=40, type="jpeg"
    )
    print(
        "SUMMARY step2:",
        (await page.get_by_test_id("wiz-summary").inner_text()).replace("\n", " | "),
    )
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
        lbl = (
            await page.get_by_test_id("wiz-step-label").inner_text()
            if await page.get_by_test_id("wiz-step-label").count()
            else "?"
        )
        print("STEP", lbl)
        w = page.get_by_test_id("wiz-next-why")
        if await w.count():
            print("WHY:", await w.inner_text())
        await page.get_by_test_id("wiz-next").click(timeout=15000)
        await page.wait_for_timeout(2500)
    main = await page.locator("main").inner_text()
    print("CONFIRM:", main.replace("\n", " | ")[:2500])
    print(
        "CHECKS: P5 60L:",
        "60,00,000" in main,
        "| Acct 40L:",
        "40,00,000" in main,
        "| code TD3E3BHK:",
        "TD3E3BHK" in main,
        "| name:",
        "tscheck-3d2-3BHK" in main,
        "| 1,500 sq ft:",
        "1,500 sq ft" in main,
    )
    await shot(page, "13c-confirm")
    await page.get_by_test_id("wiz-confirm").click()
    await page.wait_for_url("**/bookings/*-*", timeout=30000)
    await page.wait_for_timeout(5000)
    print("BOOKING URL", page.url, "TOASTS", await toasts(page))
    open("/tmp/3d3_booking_url", "w").write(page.url)
    print(
        "BOOKING PAGE:",
        (await page.locator("main").inner_text()).replace("\n", " | ")[:1500],
    )
    await shot(page, "13d-booking-page")


asyncio.run(run(body))
