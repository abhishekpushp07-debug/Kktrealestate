from h import *


async def body(page):
    await page.goto(BASE + "/projects")
    await page.get_by_test_id("new-project-btn").click(timeout=30000)
    await page.get_by_test_id("project-dialog").wait_for()
    await page.get_by_test_id("project-name").fill("tscheck-3d2-Project")
    await page.wait_for_timeout(300)
    code = page.get_by_test_id("project-code")
    print("auto code:", await code.input_value())
    await code.fill("TD3EPRJ")
    await page.get_by_test_id("project-city").fill("Patna")
    await shot(page, "00-project-dialog")
    await page.get_by_test_id("project-save").click()
    await page.wait_for_timeout(4000)
    print("URL", page.url, "TOASTS", await toasts(page))
    if await page.get_by_test_id("project-error").count():
        print("ERR", await page.get_by_test_id("project-error").inner_text())
    if "/projects/" not in page.url:
        await page.goto(BASE + "/projects")
        await page.wait_for_timeout(3000)
        await page.get_by_text("tscheck-3d2-Project").first.click()
        await page.wait_for_timeout(3000)
    print("PROJECT URL", page.url)
    open("/tmp/3d2_project_url", "w").write(page.url)
    await shot(page, "00-project-created")


asyncio.run(run(body))
