from h import *


async def body(page):
    await page.get_by_test_id("nav-masters").click()
    await page.get_by_test_id("masters-card-floor-templates").click()
    await page.get_by_test_id("floor-templates-new-btn").click(timeout=20000)
    await page.get_by_test_id("ft-name").fill("tscheck-3d2-FT")
    for n in (1, 2, 3):
        if not await page.get_by_test_id(f"ft-row-type-{n}-trigger").count():
            await page.get_by_test_id("ft-add-row").click()
        await page.get_by_test_id(f"ft-row-type-{n}-trigger").click()
        await page.wait_for_timeout(300)
        await (
            page.locator(f'[data-testid^="ft-row-type-{n}-opt-"]')
            .filter(has_text="tscheck-3d2-3BHK")
            .first.click()
        )
    print(
        "use-defaults checked:",
        await page.get_by_test_id("ft-use-defaults").is_checked(),
    )
    print(
        "FORM:",
        (await page.get_by_test_id("floor-template-form").inner_text()).replace(
            "\n", " | "
        )[:700],
    )
    await shot(page, "02-flt-form")
    await page.get_by_test_id("ft-save").click()
    await page.wait_for_timeout(2500)
    print("TOASTS", await toasts(page))
    print(
        "saved in list:",
        "tscheck-3d2-FT"
        in await page.get_by_test_id("floor-templates-list").inner_text(),
    )
    await shot(page, "02-flt-saved")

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
        await page.get_by_test_id("master-field-name").fill(f"tscheck-3d2-{n}")
        if await page.get_by_test_id("master-field-code").count():
            code = await page.get_by_test_id("master-field-code").input_value()
            if not code:
                await page.get_by_test_id("master-field-code").fill(
                    f"TD3E{n.upper().replace(' ', '')}"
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
        "tscheck-3d2-Slab 2" in await page.get_by_test_id("master-page").inner_text(),
    )
    await shot(page, "03-stages-saved")


asyncio.run(run(body))
