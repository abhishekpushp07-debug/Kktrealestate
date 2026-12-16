from h import *


async def body(page):
    purl = open("/tmp/3d2_project_url").read()
    pid = purl.split("/projects/")[1].split("?")[0]
    # What's left on project page (before stage/payment plans)
    await page.goto(BASE + f"/projects/{pid}?tab=overview")
    await page.wait_for_timeout(3500)
    wl = page.get_by_test_id("project-whats-left")
    if await wl.count():
        print("WHATS-LEFT:", (await wl.inner_text()).replace("\n", " | "))
        print(
            "\n".join(
                await tids(page, '[data-testid="project-whats-left"]', "whats-left")
            )
        )
    else:
        print("no project-whats-left on overview; trying structure")
    await shot(page, "09a-whats-left-before-plans")
    # Construction via left nav
    await page.get_by_test_id("nav-construction").click()
    await page.wait_for_timeout(3000)
    print("\n".join((await tids(page, "main", "^cu-|^cs-"))[:20]))
    await page.get_by_test_id("cu-project-trigger").click()
    await page.wait_for_timeout(400)
    await page.get_by_test_id(f"cu-project-opt-{pid}").dispatch_event("click")
    await page.wait_for_timeout(1500)
    if await page.get_by_test_id("cu-tower-trigger").count():
        t = await page.get_by_test_id("cu-tower-trigger").inner_text()
        print("TOWER TRIGGER", t)
        if "Olive" not in t:
            await page.get_by_test_id("cu-tower-trigger").click()
            await page.wait_for_timeout(400)
            await (
                page.locator('[data-testid^="cu-tower-opt-"]')
                .filter(has_text="tscheck-3d2-Olive")
                .first.dispatch_event("click")
            )
    await page.wait_for_timeout(3000)
    main = await page.locator("main").inner_text()
    print(
        "cs-no-stage-plan:",
        await page.get_by_test_id("cs-no-stage-plan").count(),
        "cs-create-stage-plan:",
        await page.get_by_test_id("cs-create-stage-plan").count(),
    )
    print(
        "has 'No stage plan yet':",
        "No stage plan yet" in main,
        "| BRICK WORK:",
        "BRICK WORK" in main,
        "| cs-stage-5:",
        await page.get_by_test_id("cs-stage-5").count(),
    )
    i = main.find("No stage plan")
    print("CTX:", main[max(0, i - 300) : i + 300].replace("\n", " | "))
    await shot(page, "06-construction-no-plan")
    if await page.get_by_test_id("cs-create-stage-plan").count():
        await page.get_by_test_id("cs-create-stage-plan").click()
        await page.wait_for_timeout(3000)
        print("CREATE LINK ->", page.url)
        await shot(page, "06-create-stage-plan-link")


asyncio.run(run(body))
