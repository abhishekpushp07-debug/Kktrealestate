from h import *


async def body(page):
    purl = open("/tmp/3d2_project_url").read()
    pid = purl.split("/projects/")[1].split("?")[0]
    bid = "75f5605f-d7ed-4fad-9695-6fc22f14b674"
    await page.goto(BASE + f"/masters/stage-plans?project={pid}&block={bid}")
    await page.wait_for_timeout(3500)
    picker = page.get_by_test_id("tsp-picker")
    print("prechecked:", await picker.locator("input:checked").count())
    print(
        "copy-from present:",
        await page.locator('[data-testid^="tsp-copy"]').count(),
        "clear-all before pick:",
        await page.get_by_test_id("tsp-clear-all").count(),
    )
    print(
        "booking badge row:",
        (
            await page.get_by_test_id("tsp-pick-TD3EOLIVEBOOKING")
            .locator("xpath=..")
            .inner_text()
        ),
    )
    await page.get_by_test_id("tsp-pick-TD3ECASTING").check()
    print("clear-all after pick:", await page.get_by_test_id("tsp-clear-all").count())
    await page.get_by_test_id("tsp-clear-all").click()
    await page.wait_for_timeout(300)
    print("after clear-all checked:", await picker.locator("input:checked").count())
    for c in ["TD3EOLIVEBOOKING", "TD3ECASTING", "TD3ESLAB1", "TD3ESLAB2"]:
        await page.get_by_test_id(f"tsp-pick-{c}").check()
    for n in range(1, 6):
        el = page.get_by_test_id(f"tsp-order-{n}")
        print(
            "ORDER",
            n,
            (await el.inner_text()).replace("\n", " ") if await el.count() else "-",
        )
    await shot(page, "07-stage-plan-form")
    await page.get_by_test_id("tsp-save").click()
    await page.wait_for_timeout(3000)
    print("TOASTS", await toasts(page))
    lab = page.get_by_test_id("tsp-label-OLV")
    print("saved label:", (await lab.inner_text()) if await lab.count() else "none")
    await shot(page, "07-stage-plan-saved")


asyncio.run(run(body))
