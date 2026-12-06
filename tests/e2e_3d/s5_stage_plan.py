from h import *


async def body(page):
    purl = open("/tmp/3d_project_url").read()
    pid = purl.split("/projects/")[1].split("?")[0]
    bid = "6062c2f9-052a-4c69-8767-0d3db504d2f4"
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
            await page.get_by_test_id("tsp-pick-TD3DOLIVEBOOKING")
            .locator("xpath=..")
            .inner_text()
        ),
    )
    await page.get_by_test_id("tsp-pick-TD3DCASTING").check()
    print("clear-all after pick:", await page.get_by_test_id("tsp-clear-all").count())
    await page.get_by_test_id("tsp-clear-all").click()
    await page.wait_for_timeout(300)
    print("after clear-all checked:", await picker.locator("input:checked").count())
    for c in ["TD3DOLIVEBOOKING", "TD3DCASTING", "TD3DSLAB1", "TD3DSLAB2"]:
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
