from h import *


async def body(page):
    await page.get_by_test_id("nav-customers").click()
    await page.wait_for_timeout(2000)
    nb = (
        page.get_by_role("link", name="New customer")
        .or_(page.get_by_role("button", name="New customer"))
        .first
    )
    await nb.click(timeout=30000)
    await page.get_by_test_id("cust-name").fill("tscheck-3d2-Cust", timeout=30000)
    await page.get_by_test_id("cust-phone").fill("9876003302")
    await shot(page, "10-cust-form")
    await page.get_by_test_id("customer-submit").click()
    await page.wait_for_timeout(3500)
    print("URL", page.url, "TOASTS", await toasts(page))
    errs = await page.evaluate(
        """() => Array.from(document.querySelectorAll('.error, [class*="error"], [id*="error"]')).map(e=>e.textContent).join(', ')"""
    )
    print("ERRORS:", errs[:300])
    await shot(page, "10-cust-after-save")
    if "/customers/" in page.url and "new" not in page.url:
        open("/tmp/3d2_cust_url", "w").write(page.url)
        btn = (
            page.locator("main")
            .get_by_role("button", name="New booking")
            .or_(page.locator("main").get_by_role("link", name="New booking"))
            .first
        )
        await btn.click(timeout=20000)
        await page.wait_for_timeout(3500)
        print("WIZ URL", page.url)
        print("\n".join((await tids(page, "main", "^wiz-(cust|customer)"))[:10]))
        main = await page.locator("main").inner_text()
        print("customer preselected (name on wizard):", "tscheck-3d2-Cust" in main)
        await shot(page, "10-wizard-customer-preselected")


asyncio.run(run(body))
