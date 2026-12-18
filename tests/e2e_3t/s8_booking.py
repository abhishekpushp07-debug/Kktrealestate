from h import *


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
    cust = open("/tmp/3t_cust_url").read()
    cid = cust.rstrip("/").split("/")[-1]
    await page.goto(BASE + f"/bookings/new?customer_id={cid}")
    await page.get_by_test_id("wiz-project-trigger").wait_for(timeout=30000)
    await page.wait_for_timeout(1500)
    if await page.get_by_test_id("wiz-resume-banner").count():
        print(
            "RESUME BANNER:",
            await page.get_by_test_id("wiz-resume-banner").inner_text(),
        )
    await pick(page, "wiz-project", "tscheck-3t-Project")
    await page.wait_for_timeout(1000)
    bt = await page.get_by_test_id("wiz-block-trigger").inner_text()
    if "Olive" not in bt:
        await pick(page, "wiz-block", "tscheck-3t-Olive")
    await page.wait_for_timeout(2500)
    await shot(page, "11a-flat-pick")
    g = await page.get_by_test_id("wiz-grid").inner_text()
    i = g.find("OLV-301")
    print("GRID OLV-301:", g[i : i + 120].replace("\n", " | "))
    await page.get_by_test_id("wiz-flat-OLV-301").click()
    await page.wait_for_timeout(3000)
    print(
        "UNIT:",
        (await page.get_by_test_id("wiz-unit").inner_text()).replace("\n", " | "),
    )
    if await page.get_by_test_id("wiz-set-price").count():
        await shot(page, "11b-no-price")
        print(
            "SETPRICE:",
            (await page.get_by_test_id("wiz-set-price").inner_text()).replace(
                "\n", " | "
            )[:600],
        )
        await page.get_by_test_id("fc-flat-amount").fill("10000000")
        await page.get_by_test_id("fc-save").click()
        await page.wait_for_timeout(3000)
        print("TOASTS", await toasts(page))
    summ = page.get_by_test_id("wiz-summary")
    print(
        "SUMMARY step1:",
        (await summ.inner_text()).replace("\n", " | ")[:600]
        if await summ.count()
        else "none",
    )
    await page.get_by_test_id("wiz-next").click(timeout=20000)
    await page.wait_for_timeout(2500)
    await shot(page, "11c-step2")
    print(
        "\n".join(
            [
                x
                for x in await tids(
                    page, "main", "^(price-|pc-|wiz-plan|wiz-account|wiz-cash)"
                )
                if "INPUT" in x or "BUTTON" in x
            ][:30]
        )
    )
    p5 = (
        page.locator('input[data-testid="price-p5"]')
        .or_(page.get_by_test_id("price-p5").locator("input"))
        .first
    )
    await p5.fill("1625000")
    await p5.press("Tab")
    await page.wait_for_timeout(1500)
    acc = (
        page.locator('input[data-testid="price-account"]')
        .or_(page.get_by_test_id("price-account").locator("input"))
        .first
    )
    print(
        "ACCOUNT",
        await acc.input_value() if await acc.count() else "?",
        "P5",
        await p5.input_value(),
    )
    if await page.get_by_test_id("wiz-plan-trigger").count():
        pt = await page.get_by_test_id("wiz-plan-trigger").inner_text()
        print("PLAN TRIGGER:", pt)
        if "CLP" not in pt:
            await pick(page, "wiz-plan", "tscheck-3t-CLP")
            await page.wait_for_timeout(1500)
    print("ACCOUNT after plan", await acc.input_value() if await acc.count() else "?")
    print("SUMMARY step2:", (await summ.inner_text()).replace("\n", " | ")[:900])
    await shot(page, "11d-step2-filled")
    w = page.get_by_test_id("wiz-next-why")
    if await w.count():
        print("WHY:", await w.inner_text())
    await page.get_by_test_id("wiz-next").click(timeout=15000)
    await page.wait_for_timeout(2500)
    while not await page.get_by_test_id("wiz-confirm").count():
        lbl = (
            await page.get_by_test_id("wiz-step-label").inner_text()
            if await page.get_by_test_id("wiz-step-label").count()
            else "?"
        )
        print("STEP", lbl)
        await shot(page, "11e-step-" + lbl[:10].replace(" ", "_").replace("/", "_"))
        await page.get_by_test_id("wiz-next").click(timeout=15000)
        await page.wait_for_timeout(2500)
    main = await page.locator("main").inner_text()
    print("CONFIRM:", main.replace("\n", " | ")[:2500])
    print(
        "CHECKS: P5 16.25L:",
        "16,25,000" in main,
        "| Acct 40L:",
        "40,00,000" in main,
        "| 56,25,000:",
        "56,25,000" in main,
        "| 1,250 sq ft saleable:",
        "1,250 sq ft saleable" in main,
        "| '— sq':",
        "— sq" in main,
    )
    # schedule fully visible at 1280?
    over = await page.evaluate(
        "() => { const r=[]; document.querySelectorAll('main *').forEach(e=>{ if(e.scrollWidth>e.clientWidth+2 && getComputedStyle(e).overflowX!=='visible' && e.clientWidth>0) r.push((e.dataset.testid||e.className||e.tagName).toString().slice(0,60)+':'+e.scrollWidth+'/'+e.clientWidth)}); return r.slice(0,10); }"
    )
    print("H-OVERFLOW:", over)
    await shot(page, "11f-confirm")
    await page.get_by_test_id("wiz-summary").screenshot(
        path=SHOTS + "/11f-confirm-summary.jpg", quality=40, type="jpeg"
    )
    await page.get_by_test_id("wiz-confirm").click()
    await page.wait_for_url("**/bookings/*-*", timeout=30000)
    await page.wait_for_timeout(5000)
    print("BOOKING URL", page.url, "TOASTS", await toasts(page))
    open("/tmp/3t_booking_url", "w").write(page.url)
    main = await page.locator("main").inner_text()
    print("BOOKING PAGE:", main.replace("\n", " | ")[:1800])
    print("Billed ₹0 · Settled present:", "Billed ₹0" in main)
    await shot(page, "11g-booking-page")


if __name__ == "__main__":
    asyncio.run(run(body))
