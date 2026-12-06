from h import *
from s8_booking import pick  # noqa


async def body(page):
    cid = open("/tmp/3d2_cust_url").read().rstrip("/").split("/")[-1]
    await page.goto(BASE + f"/bookings/new?customer_id={cid}")
    await page.get_by_test_id("wiz-project-trigger").wait_for(timeout=30000)
    await page.wait_for_timeout(1500)
    await pick(page, "wiz-project", "tscheck-3d2-Project")
    await page.wait_for_timeout(1000)
    if "Olive" not in await page.get_by_test_id("wiz-block-trigger").inner_text():
        await pick(page, "wiz-block", "tscheck-3d2-Olive")
    await page.wait_for_timeout(2500)
    await page.get_by_test_id("wiz-flat-OLV-302").click()
    await page.wait_for_timeout(2500)
    print(
        "set-price shown for OLV-302:",
        await page.get_by_test_id("wiz-set-price").count(),
    )
    if await page.get_by_test_id("wiz-set-price").count():
        await page.get_by_test_id("fc-flat-amount").fill("10000000")
        await page.get_by_test_id("fc-save").click()
        await page.wait_for_timeout(3000)
    await page.get_by_test_id("wiz-next").click(timeout=20000)
    await page.wait_for_timeout(2500)
    p5 = page.locator('input[data-testid="price-p5"]').first
    await p5.fill("6000000")
    await p5.press("Tab")
    await page.wait_for_timeout(1500)
    if await page.get_by_test_id("wiz-plan-trigger").count():
        pt = await page.get_by_test_id("wiz-plan-trigger").inner_text()
        print("PLAN TRIGGER:", pt)
        if "CLP" not in pt:
            await pick(page, "wiz-plan", "tscheck-3d2-CLP")
    await page.wait_for_timeout(4000)
    sp = page.get_by_test_id("schedule-preview")
    print(
        "SCHED BOX",
        await sp.bounding_box(),
        "PLAN BOX",
        await page.get_by_test_id("wiz-plan-trigger").bounding_box(),
    )
    print(
        "SCHED parent scroll/client",
        await sp.evaluate(
            "e => [e.parentElement.scrollWidth, e.parentElement.clientWidth, e.scrollWidth]"
        ),
    )
    await sp.scroll_into_view_if_needed()
    await page.wait_for_timeout(500)
    await shot(page, "11g-schedule-in-view")
    await sp.screenshot(
        path=SHOTS + "/11g-schedule-element.jpg", quality=40, type="jpeg"
    )
    print(
        "SCHEDULE TEXT after 5.5s:",
        (await page.get_by_test_id("schedule-preview").inner_text())
        .replace("\n", " | ")
        .replace("\t", " "),
    )
    print(
        "SUMMARY:",
        (await page.get_by_test_id("wiz-summary").inner_text()).replace("\n", " | "),
    )
    print(
        "P5 input:",
        await p5.input_value(),
        "ACCOUNT input:",
        await page.locator('input[data-testid="price-account"]').first.input_value(),
    )
    main = page.locator("main")
    t = await main.inner_text()
    i = t.find("Payment plan")
    print("STEP2 PLAN SECTION:", t[i : i + 900].replace("\n", " | "))
    sched = page.locator(
        '[data-testid*="schedule"], [data-testid*="timeline"], [data-testid="wiz-plan-step"]'
    )
    print(
        "schedule testids:",
        await sched.evaluate_all("els => els.map(e => e.dataset.testid)"),
    )
    over = await page.evaluate(
        "() => { const r=[]; document.querySelectorAll('main *').forEach(e=>{ const b=e.getBoundingClientRect(); if(b.width>0 && b.right>window.innerWidth+1) r.push((e.dataset.testid||e.tagName)+':'+Math.round(b.right))}); return r.slice(0,10); }"
    )
    print("ELEMENTS PAST RIGHT EDGE:", over)
    await page.get_by_test_id("wiz-plan-trigger").scroll_into_view_if_needed()
    await page.mouse.wheel(0, 400)
    await page.wait_for_timeout(800)
    await shot(page, "11h-step2-schedule")
    await page.mouse.wheel(0, 600)
    await page.wait_for_timeout(800)
    await shot(page, "11i-step2-schedule-bottom")
    if await page.get_by_test_id("wiz-discard").count():
        await page.get_by_test_id("wiz-discard").click()
        await page.wait_for_timeout(1000)
        print("discarded draft")


asyncio.run(run(body))
