# 3D1 items 5,10 + quick: booking header type name, Overview Next bill due (sum + count), schedule-held, ledger Mode 'P5 mode'
from h import *
import re, json

FLAT = "OLV-301"


async def body(page):
    bk = open(f"/tmp/3d1_booking_url_{FLAT}").read()
    await page.goto(bk)
    await page.get_by_test_id("booking-tabs").wait_for(timeout=40000)
    await page.wait_for_timeout(2500)
    main = await page.locator("main").inner_text()
    print("HEADER:", main[:400].replace("\n", " | "))
    print(
        "  type name in header:",
        "tscheck-3d1-3BHK" in main[:600],
        "| code TD313BHK in header:",
        "TD313BHK" in main[:600],
    )
    nd = page.get_by_test_id("booking-next-due-card")
    print(
        "NEXT DUE CARD:",
        (await nd.inner_text()).replace("\n", " | ") if await nd.count() else "NONE",
    )
    await nd.screenshot(path=SHOTS + "/c1-next-due.jpg", quality=40, type="jpeg")
    await shot(page, "c1-overview")
    await (
        page.get_by_role("tab", name="Bills & Receipts")
        .or_(page.get_by_role("button", name="Bills & Receipts"))
        .first.click()
    )
    await page.wait_for_timeout(3500)
    rows = await page.eval_on_selector_all(
        '[data-testid="demands-table"] tbody tr',
        "els => els.map(e => e.innerText.replace(/\\n/g,' ').replace(/\\t/g,' | '))",
    )
    for r in rows:
        print("BILL:", r)
    h = page.get_by_test_id("schedule-held")
    print("SCHEDULE-HELD:", await h.inner_text() if await h.count() else "NONE")
    if await h.count():
        await h.scroll_into_view_if_needed()
    await shot(page, "c2-schedule-held")
    # small P5 payment -> ledger Mode column
    if "--pay" in __import__("sys").argv:
        await page.get_by_test_id("post-payment-btn").click()
        sheet = page.get_by_test_id("post-payment-sheet")
        await sheet.wait_for(timeout=20000)
        await page.wait_for_timeout(1500)
        await page.get_by_test_id("pp-mode-trigger").click()
        await page.wait_for_timeout(400)
        opts = page.locator('[data-testid^="pp-mode-opt-"]')
        names = await opts.all_inner_texts()
        print("MODES", names)
        tgt = [i for i, n in enumerate(names) if re.search(r"^Cash|P5", n)]
        await opts.nth(tgt[0] if tgt else 0).click()
        await page.get_by_test_id("pp-amount").fill("100000")
        if await page.get_by_test_id("pp-instrument").count():
            await page.get_by_test_id("pp-instrument").fill("TSCHECK3D1P5")
        await page.wait_for_timeout(1200)
        async with page.expect_response(
            lambda r: r.url.endswith("/api/payments") and r.request.method == "POST",
            timeout=30000,
        ) as ri:
            await page.get_by_test_id("pp-submit").click()
        r = await ri.value
        j = await r.json()
        print("PAY POST", r.status, j.get("id"), j.get("receipt_number"))
        json.dump([j.get("id")], open("/tmp/3d1_pay_ids", "w"))
        await page.wait_for_timeout(2500)
        await page.keyboard.press("Escape")
        await page.reload()
        await page.wait_for_timeout(3000)
    await (
        page.get_by_role("tab", name="Ledger")
        .or_(page.get_by_role("button", name="Ledger"))
        .first.click()
    )
    await page.wait_for_timeout(3500)
    lt = await page.get_by_test_id("booking-ledger-tab").inner_text()
    print(
        "LEDGER has 'Cash(P5 mode)':",
        "Cash(P5 mode)" in lt,
        "| has 'P5 mode':",
        "P5 mode" in lt,
    )
    rows = await page.eval_on_selector_all(
        '[data-testid="booking-ledger-tab"] table tbody tr',
        "els => els.map(e => e.innerText.replace(/\\n/g,' ').replace(/\\t/g,' | '))",
    )
    for r in rows[-8:]:
        print("LEDGER:", r)
    await shot(page, "c3-ledger")


asyncio.run(run(body))
