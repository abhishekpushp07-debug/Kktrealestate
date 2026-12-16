from h import *
import time


async def body(page):
    purl = open("/tmp/3d2_project_url").read()
    pid = purl.split("/projects/")[1].split("?")[0]
    await page.get_by_test_id("nav-construction").click()
    await page.wait_for_timeout(2500)
    await page.get_by_test_id("cu-project-trigger").click()
    await page.wait_for_timeout(400)
    await page.get_by_test_id(f"cu-project-opt-{pid}").dispatch_event("click")
    await page.wait_for_timeout(1500)
    t = await page.get_by_test_id("cu-tower-trigger").inner_text()
    if "Olive" not in t:
        await page.get_by_test_id("cu-tower-trigger").click()
        await page.wait_for_timeout(400)
        await (
            page.locator('[data-testid^="cu-tower-opt-"]')
            .filter(has_text="tscheck-3d2-Olive")
            .first.dispatch_event("click")
        )
    await page.wait_for_timeout(3000)
    print("\n".join((await tids(page, "main", "^cs-stage-[0-9]"))[:8]))
    print("cs-stage-5:", await page.get_by_test_id("cs-stage-5").count())
    await shot(page, "12a-construction-plan")
    await page.get_by_test_id("cs-stage-select-trigger").click()
    await page.wait_for_timeout(400)
    opts = page.locator('[data-testid^="cs-stage-select-opt-"]')
    print("STAGE OPTS", await opts.all_inner_texts())
    await opts.filter(has_text="tscheck-3d2-Casting").first.click()
    await page.get_by_test_id("cs-mark-btn").click()
    t0 = time.time()
    dlg = page.get_by_test_id("cs-confirm-dialog")
    await dlg.wait_for()
    state = "stuck"
    for _ in range(60):
        if (
            await page.get_by_test_id("cs-preview-headline").count()
            or await page.get_by_test_id("cs-preview-no-dues").count()
        ):
            state = "preview"
            break
        if await page.get_by_test_id("cs-preview-fallback").count():
            state = "fallback"
            break
        await page.wait_for_timeout(100)
    print(f"PREVIEW STATE {state} after {time.time() - t0:.2f}s")
    print("DIALOG:", (await dlg.inner_text()).replace("\n", " | ")[:1200])
    await shot(page, "12b-stage-complete-dialog")
    await page.get_by_test_id("cs-confirm-btn").click()
    await page.wait_for_timeout(4000)
    print("TOASTS", await toasts(page), "dialog open:", await dlg.count())
    await shot(page, "12c-after-casting")
    # booking bills list
    bk = open("/tmp/3d2_booking_url").read()
    await page.goto(bk + "?tab=bills")
    await page.wait_for_timeout(3000)
    tab = (
        page.get_by_role("tab", name="Bills & Receipts")
        .or_(page.get_by_role("button", name="Bills & Receipts"))
        .first
    )
    await tab.click()
    await page.wait_for_timeout(3000)
    pcts = await page.eval_on_selector_all(
        '[data-testid^="demand-pct-"]',
        "els => els.map(e => e.dataset.testid + ' => ' + e.innerText.replace(/\\n/g,' / '))",
    )
    print("DEMAND PCT:", pcts)
    m = await page.locator("main").inner_text()
    i = m.find("Casting")
    print("BILLS TEXT:", m[max(0, i - 1200) : i + 1200].replace("\n", " | "))
    await shot(page, "12d-bills-list")


asyncio.run(run(body))
