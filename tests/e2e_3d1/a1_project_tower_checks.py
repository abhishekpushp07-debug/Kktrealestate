# 3D1 items 1,3,4,7: new project + tower, Construction tab no-plan text, Structure checks/tower line/flat chips
from h import *


async def body(page):
    print(
        "BUNDLE:",
        await page.evaluate(
            "() => [...document.scripts].map(s=>s.src).filter(s=>s.includes('main.'))"
        ),
    )
    import os

    if not os.path.exists("/tmp/3d1_project_url"):
        await page.goto(BASE + "/projects")
        await page.get_by_test_id("new-project-btn").click(timeout=30000)
        await page.get_by_test_id("project-dialog").wait_for()
        await page.get_by_test_id("project-name").fill("tscheck-3d1-Project")
        await page.wait_for_timeout(300)
        await page.get_by_test_id("project-code").fill("TD31PRJ")
        await page.get_by_test_id("project-city").fill("Patna")
        await page.get_by_test_id("project-save").click()
        await page.wait_for_timeout(4000)
        print("URL", page.url, "TOASTS", await toasts(page))
        if "/projects/" not in page.url:
            await page.goto(BASE + "/projects")
            await page.wait_for_timeout(3000)
            await page.get_by_text("tscheck-3d1-Project").first.click()
            await page.wait_for_timeout(3000)
        open("/tmp/3d1_project_url", "w").write(page.url)
    await page.goto(
        open("/tmp/3d1_project_url").read().split("?")[0] + "?tab=structure"
    )
    await page.wait_for_timeout(3500)
    if not await page.get_by_test_id("structure-tower-OLV").count():
        await page.get_by_test_id("structure-add-tower").click()
        dlg = page.get_by_test_id("tower-dialog")
        await dlg.wait_for()
        await page.get_by_test_id("tower-name").fill("tscheck-3d1-Olive")
        await page.wait_for_timeout(300)
        await page.get_by_test_id("tower-code").fill("OLV")
        await page.get_by_test_id("tower-floors").fill("3")
        await page.get_by_test_id("tower-floor-template-trigger").click()
        await page.wait_for_timeout(400)
        await (
            page.locator('[data-testid^="tower-floor-template-opt-"]')
            .filter(has_text="tscheck-3d1-FT")
            .first.click()
        )
        await page.wait_for_timeout(500)
        await page.get_by_test_id("tower-save").click()
        await page.wait_for_timeout(1500)
        if await page.get_by_test_id("tower-warnings-ok").count():
            print("WARNINGS:", await page.get_by_test_id("tower-warnings").inner_text())
            await page.get_by_test_id("tower-warnings-ok").click()
        await page.wait_for_timeout(4000)
        print("TOASTS", await toasts(page))
        if await page.get_by_test_id("tower-error").count():
            print("TOWER ERROR", await page.get_by_test_id("tower-error").inner_text())
    purl = open("/tmp/3d1_project_url").read()
    pid = purl.split("/projects/")[1].split("?")[0]
    print("PID", pid)
    # Construction tab
    await page.goto(BASE + f"/projects/{pid}?tab=construction")
    await page.wait_for_timeout(3500)
    c = page.get_by_test_id("project-construction")
    print(
        "CONSTRUCTION:",
        (await c.inner_text()).replace("\n", " | ") if await c.count() else "none",
    )
    np_ = page.get_by_test_id("construction-no-plan-OLV")
    print(
        "no-plan count:",
        await np_.count(),
        "| '0 of 0' present:",
        "0 of 0" in (await page.locator("main").inner_text()),
        "| 'All stages complete':",
        "All stages complete" in (await page.locator("main").inner_text()),
    )
    lnk = page.get_by_test_id("construction-create-plan-OLV")
    if await lnk.count():
        print("LINK href:", await lnk.get_attribute("href"))
    await shot(page, "a1-construction-no-plan")
    if await lnk.count():
        await lnk.click()
        await page.wait_for_timeout(3000)
        print("LINK ->", page.url.replace(BASE, ""))
        await shot(page, "a1-stage-plan-target")
    # Structure
    await page.goto(BASE + f"/projects/{pid}?tab=structure")
    await page.wait_for_timeout(4000)
    wl = page.get_by_test_id("structure-whats-left")
    print(
        "WHATS-LEFT:",
        (await wl.inner_text()).replace("\n", " | ") if await wl.count() else "none",
    )
    pl = page.get_by_test_id("structure-plans-OLV")
    print("TOWER LINE:", await pl.inner_text() if await pl.count() else "none")
    chips = await page.eval_on_selector_all(
        '[data-testid^="flat-chip-"]',
        "els => els.slice(0,4).map(e => e.innerText.replace(/\\n/g,' / '))",
    )
    print("CHIPS:", chips)
    await shot(page, "a1-structure")
    fix = page.get_by_test_id("whats-left-fix-no_stage_plan")
    if await fix.count():
        await fix.first.click()
        await page.wait_for_timeout(3000)
        print("FIX no_stage_plan ->", page.url.replace(BASE, ""))


asyncio.run(run(body))
