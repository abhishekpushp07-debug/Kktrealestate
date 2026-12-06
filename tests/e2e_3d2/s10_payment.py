from h import *


async def pay(page, mode_rx, amount, label):
    await page.get_by_test_id("post-payment-btn").click()
    sheet = page.get_by_test_id("post-payment-sheet")
    await sheet.wait_for(timeout=20000)
    await page.wait_for_timeout(1500)
    await page.get_by_test_id("pp-mode-trigger").click()
    await page.wait_for_timeout(400)
    opts = page.locator('[data-testid^="pp-mode-opt-"]')
    names = await opts.all_inner_texts()
    print("MODES", names)
    import re

    tgt = [i for i, n in enumerate(names) if re.search(mode_rx, n)]
    await opts.nth(tgt[0] if tgt else 0).click()
    await page.get_by_test_id("pp-amount").fill(str(amount))
    if await page.get_by_test_id("pp-instrument").count():
        await page.get_by_test_id("pp-instrument").fill("TSCHECK3D2UTR01")
    await page.wait_for_timeout(1200)
    print("SHEET", label, (await sheet.inner_text()).replace("\n", " | ")[:1000])
    await shot(page, f"13a-sheet-{label}")
    async with page.expect_response(
        lambda r: r.url.endswith("/api/payments") and r.request.method == "POST",
        timeout=30000,
    ) as ri:
        await page.get_by_test_id("pp-submit").click()
    r = await ri.value
    j = await r.json()
    print(
        "POST",
        label,
        r.status,
        "id",
        j.get("id"),
        "receipt_number",
        j.get("receipt_number"),
        "document_number",
        j.get("document_number"),
    )
    await page.wait_for_timeout(2500)
    print("TOASTS", await toasts(page))
    if await page.get_by_test_id("pp-receipt-number").count():
        print(
            "SUCCESS PANEL NUMBER:",
            await page.get_by_test_id("pp-receipt-number").inner_text(),
        )
        print(
            "SUCCESS PANEL:",
            (await page.get_by_test_id("pp-success").inner_text()).replace("\n", " | ")[
                :300
            ],
        )
    await shot(page, f"13b-success-{label}")
    await page.keyboard.press("Escape")
    await page.wait_for_timeout(800)
    return j


async def body(page):
    bk = open("/tmp/3d2_booking_url").read()
    await page.goto(bk)
    await page.get_by_test_id("booking-tabs").wait_for(timeout=40000)
    await page.wait_for_timeout(2000)
    j1 = await pay(page, r"^Cash|P5", 600000, "p5")
    j2 = await pay(page, r"^NEFT", 404000, "account")
    json.dump([j1.get("id"), j2.get("id")], open("/tmp/3d2_pay_ids", "w"))
    await page.reload()
    await page.wait_for_timeout(3000)
    await (
        page.get_by_role("tab", name="Bills & Receipts")
        .or_(page.get_by_role("button", name="Bills & Receipts"))
        .first.click()
    )
    await page.wait_for_timeout(3000)
    for j in (j1, j2):
        el = page.get_by_test_id(f"bk-receipt-doc-{j.get('id')}")
        print(
            "BK RECEIPT DOC",
            (await el.inner_text()).replace("\n", " / ")
            if await el.count()
            else "MISSING",
        )
    await shot(page, "13c-booking-receipts")
    await (
        page.get_by_role("tab", name="Ledger")
        .or_(page.get_by_role("button", name="Ledger"))
        .first.click()
    )
    await page.wait_for_timeout(3000)
    led = await page.eval_on_selector_all(
        '[data-testid^="ledger-doc-"]',
        "els => els.map(e => e.dataset.testid + ' => ' + e.innerText.replace(/\\n/g,' / '))",
    )
    print("LEDGER DOCS", led)
    await shot(page, "13d-ledger")
    await page.goto(BASE + "/payments")
    await page.wait_for_timeout(4000)
    for j in (j1, j2):
        el = page.get_by_test_id(f"receipt-doc-{j.get('id')}")
        print(
            "PAYMENTS LIST DOC",
            (await el.inner_text()).replace("\n", " / ")
            if await el.count()
            else "MISSING (maybe not on first page)",
        )
    await shot(page, "13e-payments-list")
    # receipt print page
    for j, lab in ((j1, "p5"), (j2, "acct")):
        await page.goto(BASE + f"/print/receipt/{j.get('id')}")
        await page.wait_for_timeout(5000)
        t = await page.locator("body").inner_text()
        print(
            "PRINT",
            lab,
            "has ₹:",
            "₹" in t,
            "| has 'Rs':",
            "Rs." in t or "Rs " in t,
            "| doc:",
            j.get("document_number") in t if j.get("document_number") else None,
        )
        print("PRINT TEXT", t.replace("\n", " | ")[:500])
        await shot(page, f"13f-print-{lab}")


asyncio.run(run(body))
