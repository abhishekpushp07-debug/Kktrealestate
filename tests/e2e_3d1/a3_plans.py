# 3D1 setup: 4 construction stages, stage plan for OLV, payment plan tscheck-3d1-CLP; then re-check Structure tower line
from h import *

STAGES = [
    ("Booking", "TD31BOOKING"),
    ("Casting", "TD31CASTING"),
    ("Slab 1", "TD31SLAB1"),
    ("Slab 2", "TD31SLAB2"),
]


async def body(page):
    purl = open("/tmp/3d1_project_url").read()
    pid = purl.split("/projects/")[1].split("?")[0]
    bid = "e2d2c9b7-442b-4f12-93bb-50090ecf7b84"
    await page.get_by_test_id("nav-masters").click()
    await page.get_by_test_id("masters-card-floor-templates").click()
    await page.get_by_test_id("masters-link-construction-stages").click()
    await page.wait_for_timeout(2000)
    mp = await page.get_by_test_id("master-page").inner_text()
    for n, code in STAGES:
        if f"tscheck-3d1-{n}" in mp:
            print("exists", n)
            continue
        await page.get_by_test_id("master-new-btn").click(timeout=20000)
        await page.wait_for_timeout(600)
        await page.get_by_test_id("master-field-name").fill(f"tscheck-3d1-{n}")
        if await page.get_by_test_id("master-field-code").count():
            await page.get_by_test_id("master-field-code").fill(code)
        await page.wait_for_timeout(400)
        await page.get_by_test_id("master-form-submit").click()
        await page.wait_for_timeout(2000)
        print("TOASTS", n, await toasts(page))
    # stage plan
    await page.goto(BASE + f"/masters/stage-plans?project={pid}&block={bid}")
    await page.wait_for_timeout(3500)
    for _, c in STAGES:
        await page.get_by_test_id(f"tsp-pick-{c}").check()
    await page.get_by_test_id("tsp-save").click()
    await page.wait_for_timeout(3000)
    print("SP TOASTS", await toasts(page))
    # payment plan
    await page.goto(BASE + f"/masters/payment-plans?project={pid}")
    await page.get_by_test_id("tpp-new").wait_for(timeout=30000)
    proj = page.locator('[data-testid$="project-trigger"]').first
    if "tscheck-3d1-Project" not in await proj.inner_text():
        await proj.click()
        await page.wait_for_timeout(400)
        await (
            page.locator('[data-testid*="project-opt-"]')
            .filter(has_text="tscheck-3d1-Project")
            .first.click()
        )
    await page.get_by_test_id("tpp-new").click()
    await page.wait_for_timeout(800)
    if await page.get_by_test_id("tpp-base-name").count():
        await page.get_by_test_id("tpp-base-name").fill("tscheck-3d1-CLP")
    await page.get_by_test_id("tpp-tower-OLV").check()
    await page.wait_for_timeout(800)
    for i, pct in enumerate([10, 30, 30, 30]):
        await page.get_by_test_id(f"tpp-pct-OLV-{i + 1}").fill(str(pct))
    await page.wait_for_timeout(500)
    await shot(page, "a3-pp-filled")
    await page.get_by_test_id("tpp-save").click()
    await page.wait_for_timeout(3000)
    print("PP TOASTS", await toasts(page))
    r = page.get_by_test_id("tpp-row-OLV")
    print(
        "ROW:",
        (await r.inner_text()).replace("\n", " | ") if await r.count() else "none",
    )
    await page.goto(BASE + f"/projects/{pid}?tab=structure")
    await page.wait_for_timeout(4000)
    print("TOWER LINE:", await page.get_by_test_id("structure-plans-OLV").inner_text())
    print(
        "WHATS-LEFT:",
        (await page.get_by_test_id("structure-whats-left").inner_text()).replace(
            "\n", " | "
        ),
    )
    await page.goto(BASE + f"/projects/{pid}?tab=construction")
    await page.wait_for_timeout(3000)
    print(
        "CONSTRUCTION:",
        (await page.get_by_test_id("project-construction").inner_text()).replace(
            "\n", " | "
        ),
    )


asyncio.run(run(body))
