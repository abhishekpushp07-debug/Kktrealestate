from h import *


async def body(page):
    purl = open("/tmp/3d2_project_url").read()
    pid = purl.split("/projects/")[1].split("?")[0]
    await page.goto(BASE + f"/masters/payment-plans?project={pid}")
    await page.wait_for_timeout(3500)
    if "payment-plans" not in page.url:
        print("URL", page.url)
    await page.get_by_test_id("tpp-new").wait_for(timeout=30000)
    proj = page.locator('[data-testid$="project-trigger"]').first
    print("proj trigger:", await proj.inner_text())
    if "tscheck-3d2-Project" not in await proj.inner_text():
        await proj.click()
        await page.wait_for_timeout(400)
        await (
            page.locator('[data-testid*="project-opt-"]')
            .filter(has_text="tscheck-3d2-Project")
            .first.click()
        )
    await page.get_by_test_id("tpp-new").click()
    await page.wait_for_timeout(800)
    if await page.get_by_test_id("tpp-base-name").count():
        await page.get_by_test_id("tpp-base-name").fill("tscheck-3d2-CLP")
    await page.get_by_test_id("tpp-tower-OLV").check()
    await page.wait_for_timeout(800)
    form = page.get_by_test_id("tower-payment-plan-form")
    print(
        "\n".join(
            await tids(
                page, '[data-testid="tower-payment-plan-form"]', "^tpp-(due|pct)"
            )
        )
    )
    for i, pct in enumerate([10, 30, 30, 30]):
        await page.get_by_test_id(f"tpp-pct-OLV-{i + 1}").fill(str(pct))
    await page.wait_for_timeout(500)
    print("FORM:", (await form.inner_text()).replace("\n", " | ")[:1500])
    await shot(page, "08-pp-filled")
    await page.get_by_test_id("tpp-save").click()
    await page.wait_for_timeout(3000)
    print("TOASTS", await toasts(page))
    r = page.get_by_test_id("tpp-row-OLV")
    print(
        "ROW:",
        (await r.inner_text()).replace("\n", " | ") if await r.count() else "none",
    )
    await shot(page, "08-pp-saved")
    # What's left after plans
    await page.goto(BASE + f"/projects/{pid}?tab=overview")
    await page.wait_for_timeout(3500)
    wl = page.get_by_test_id("project-whats-left")
    print("WHATS-LEFT:", (await wl.inner_text()).replace("\n", " | "))
    links = await page.eval_on_selector_all(
        '[data-testid^="whats-left-"]',
        "els => els.map(e => e.dataset.testid + ' -> ' + ([...e.querySelectorAll('a')].map(a => a.getAttribute('href')).join(',') || (e.tagName==='A'?e.getAttribute('href'):'') || 'NO-LINK') + ' btn:' + e.querySelectorAll('button').length)",
    )
    print("\n".join(links))
    await shot(page, "09-whats-left-after-plans")
    for row in ["towers", "flats", "priced", "stage_plans", "payment_plans"]:
        await page.goto(BASE + f"/projects/{pid}?tab=overview")
        await page.wait_for_timeout(2500)
        el = page.get_by_test_id(f"whats-left-{row}")
        clk = el.locator("a, button").first
        if await clk.count():
            await clk.click()
        else:
            await el.click()
        await page.wait_for_timeout(2000)
        print("ROW", row, "->", page.url.replace(BASE, ""))


asyncio.run(run(body))
