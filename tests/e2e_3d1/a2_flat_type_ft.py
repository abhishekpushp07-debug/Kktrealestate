# 3D1 quick: new Flat type form starts with no Areas row; half-filled area row -> inline ft-form-error (no native popup). Then floor template.
from h import *


async def body(page):
    await page.get_by_test_id("nav-masters").click()
    await page.get_by_test_id("masters-card-flat-types").click()
    await page.get_by_test_id("master-new-btn").click(timeout=30000)
    await page.wait_for_timeout(1200)
    sheet = page.get_by_test_id("flat-type-form-sheet")
    print(
        "AREA ROWS at start:",
        await page.locator('[data-testid^="ft-area-row-"]').count(),
        "| ROOM ROWS at start:",
        await page.locator('[data-testid^="ft-room-row-"]').count(),
    )
    await shot(page, "a2-ft-empty")
    await page.get_by_test_id("ft-name-input").fill("tscheck-3d1-3BHK")
    await page.get_by_test_id("ft-code-input").fill("TD313BHK")
    await page.get_by_test_id("ft-bhk-input").fill("3")
    await page.get_by_test_id("ft-saleable-input").fill("1500")
    # remove any room rows that start empty
    await page.get_by_test_id("ft-room-0-type").click()
    await page.locator('[data-testid^="ft-room-0-type-option-"]').first.click()
    await page.get_by_test_id("ft-room-0-label").fill("Living")
    await page.get_by_test_id("ft-room-0-length").fill("18")
    await page.get_by_test_id("ft-room-0-width").fill("14")
    await page.get_by_test_id("ft-add-area-btn").click()
    await page.wait_for_timeout(300)
    await page.get_by_test_id("ft-area-0-type").click()
    await page.wait_for_timeout(300)
    opts = page.locator('[data-testid^="ft-area-0-type-option-"]')
    o = opts.filter(has_text="Saleable")
    if not await o.count():
        o = opts.filter(has_text="Super")
    await o.first.click()
    # leave value empty -> half-filled
    await page.get_by_test_id("ft-form-submit").click()
    await page.wait_for_timeout(1500)
    err = page.get_by_test_id("ft-form-error")
    print("FT-FORM-ERROR:", (await err.inner_text()) if await err.count() else "NONE")
    vm = await page.evaluate(
        "() => [...document.querySelectorAll('[data-testid=flat-type-form-sheet] input')].filter(i=>i.validationMessage).map(i=>i.dataset.testid+':'+i.validationMessage)"
    )
    print("native validationMessages (would only pop if form validates natively):", vm)
    print(
        "form noValidate:",
        await page.evaluate(
            "() => document.querySelector('[data-testid=flat-type-form-sheet] form')?.noValidate"
        ),
    )
    print("sheet still open:", await sheet.count(), "TOASTS", await toasts(page))
    await shot(page, "a2-ft-half-area-error")
    await page.get_by_test_id("ft-area-0-value").fill("1500")
    await page.get_by_test_id("ft-form-submit").click()
    await page.wait_for_timeout(3000)
    print("after save TOASTS", await toasts(page), "sheet open:", await sheet.count())
    if await err.count():
        print("ERR still:", await err.inner_text())
    # floor template
    await page.get_by_test_id("nav-masters").click()
    await page.get_by_test_id("masters-card-floor-templates").click()
    await page.get_by_test_id("floor-templates-new-btn").click(timeout=20000)
    await page.get_by_test_id("ft-name").fill("tscheck-3d1-FT")
    for n in (1, 2, 3):
        if not await page.get_by_test_id(f"ft-row-type-{n}-trigger").count():
            await page.get_by_test_id("ft-add-row").click()
        await page.get_by_test_id(f"ft-row-type-{n}-trigger").click()
        await page.wait_for_timeout(300)
        await (
            page.locator(f'[data-testid^="ft-row-type-{n}-opt-"]')
            .filter(has_text="tscheck-3d1-3BHK")
            .first.click()
        )
    await page.get_by_test_id("ft-save").click()
    await page.wait_for_timeout(2500)
    print("FT TOASTS", await toasts(page))
    print(
        "saved in list:",
        "tscheck-3d1-FT"
        in await page.get_by_test_id("floor-templates-list").inner_text(),
    )


asyncio.run(run(body))
