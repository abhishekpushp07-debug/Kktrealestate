from h import *


async def body(page):
    await page.get_by_test_id("nav-masters").click()
    await page.get_by_test_id("masters-card-flat-types").click()
    await page.get_by_test_id("master-new-btn").click(timeout=30000)
    await page.wait_for_timeout(1000)
    await shot(page, "01-ft-form-empty")
    print(
        "\n".join(
            (await tids(page, '[data-testid="flat-type-form-sheet"]', "^ft-"))[:60]
        )
    )
    await page.get_by_test_id("ft-name-input").fill("tscheck-3d2-3BHK")
    if await page.get_by_test_id("ft-code-input").count():
        await page.get_by_test_id("ft-code-input").fill("TD3E3BHK")
    await page.get_by_test_id("ft-bhk-input").fill("3")
    await page.get_by_test_id("ft-saleable-input").fill("1500")
    rooms = [["Living", 18, 14], ["Bedroom", 14, 12], ["Kitchen", 10, 8]]
    for i, r in enumerate(rooms):
        if not await page.get_by_test_id(f"ft-room-row-{i}").count():
            await page.get_by_test_id("ft-add-room-btn").click()
        await page.get_by_test_id(f"ft-room-{i}-type").click()
        await page.locator(f'[data-testid^="ft-room-{i}-type-option-"]').nth(i).click()
        await page.get_by_test_id(f"ft-room-{i}-label").fill(r[0])
        await page.get_by_test_id(f"ft-room-{i}-length").fill(str(r[1]))
        await page.get_by_test_id(f"ft-room-{i}-width").fill(str(r[2]))
    await page.get_by_test_id("ft-area-0-type").click()
    await page.wait_for_timeout(300)
    opts = page.locator('[data-testid^="ft-area-0-type-option-"]')
    print("AREA TYPE OPTS", await opts.all_inner_texts())
    o = opts.filter(has_text="Saleable")
    if not await o.count():
        o = opts.filter(has_text="Super")
    await o.first.click()
    await page.get_by_test_id("ft-area-0-value").fill("1500")
    await page.wait_for_timeout(800)
    sheet = page.get_by_test_id("flat-type-form-sheet")
    txt = await sheet.inner_text()
    print(
        "HAS 'Saleable area (used for booking)':",
        "Saleable area (used for booking)" in txt,
        "| HAS 'Legacy area':",
        "Legacy area" in txt,
    )
    i = txt.find("Saleable area")
    print("AREA-SUMMARY:", txt[max(0, i - 200) : i + 300].replace("\n", " | "))
    await shot(page, "01-ft-form-filled")
    await page.get_by_test_id("ft-form-submit").click()
    await page.wait_for_timeout(3000)
    print("TOASTS", await toasts(page))
    print("sheet open after save:", await sheet.count())
    print(
        "list contains:",
        "tscheck-3d2-3BHK" in await page.get_by_test_id("master-page").inner_text(),
    )
    await shot(page, "01-ft-saved")


asyncio.run(run(body))
