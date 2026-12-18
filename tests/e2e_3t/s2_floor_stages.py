from h import *


async def body(page):
    await page.goto(BASE + "/masters")
    await page.wait_for_timeout(2500)
    # Stages
    await page.get_by_test_id("masters-link-construction-stages").click()
    await page.wait_for_timeout(1500)
    bc = await page.locator(
        "header, nav[aria-label*=read], [data-testid*=breadcrumb]"
    ).first.inner_text()
    print("BREADCRUMB:", bc.replace("\n", " > ")[:120])
    for i, n in enumerate(["Olive booking", "Casting", "Slab 1", "Slab 2"]):
        await page.get_by_test_id("master-new-btn").click(timeout=20000)
        await page.wait_for_timeout(600)
        await page.get_by_test_id("master-field-name").fill(f"tscheck-3t-{n}")
        if await page.get_by_test_id("master-field-code").count():
            code = await page.get_by_test_id("master-field-code").input_value()
            if not code:
                await page.get_by_test_id("master-field-code").fill(
                    f"T3TC{n.upper().replace(' ', '')}"
                )
            print(
                "CODE", n, await page.get_by_test_id("master-field-code").input_value()
            )
        await page.wait_for_timeout(500)
        sh = page.get_by_test_id("master-form-sheet")
        t = await sh.inner_text()
        if i == 0:
            print(
                "BOOKING HINT:",
                "Tip: a payment plan row for this stage can be due on the booking date"
                in t,
            )
            bb = await sh.bounding_box()
            print("SHEET BOX", bb)
            sub = await page.get_by_test_id("master-form-submit").bounding_box()
            print("SUBMIT BOX", sub)
            sh_scroll = await sh.evaluate("e => [e.scrollHeight, e.clientHeight]")
            print("SHEET scroll/client", sh_scroll)
            print("SHEET TEXT:", t.replace("\n", " | ")[:600])
            await shot(page, "03-stage-form-booking")
        await page.get_by_test_id("master-form-submit").click()
        await page.wait_for_timeout(2000)
        print("TOASTS", n, await toasts(page), "sheet still open:", await sh.count())
    print(
        "all saved:",
        "tscheck-3t-Slab 2" in await page.get_by_test_id("master-page").inner_text(),
    )
    await shot(page, "03-stages-saved")


asyncio.run(run(body))
