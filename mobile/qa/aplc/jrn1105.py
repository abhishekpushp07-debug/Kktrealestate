"""JRN-1105 (+ JRN-1108 / Q-1672): ZZ App Test 6 — transfer to the free flat C-1202 with the grid picker (Confirm
tapped twice); then swap ZZ App Test 6 with ZZ App Test 7 with the first answer dropped after the server saved it;
then the SAME_FLAT refusal (the transfer body's flat swapped in flight for the booking's own flat: refused before any
write). Website reads after each (Q-1671). Real writes: 1 transfer (BK-2627-3380) + 1 swap (3380 ↔ 3381)."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import action, inside, kit, pin, run, shot, text  # noqa: E402

T6, T7 = "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2", "693ac3e7-becb-47aa-989b-6dc6572cf86f"
C1202 = "d7413d6b-c7b3-44c7-bf84-8a7f9afd0ab8"
out = {}


def flat_of(bid):
    s, b, _ = kit.web("GET", f"/bookings/{bid}")
    return {"booking": b["booking_number"], "status": b["status"], "flat_id": b["flat_id"], "flat": b["flat_snapshot"]["flat_number"], "version": b["version"]}


def flat_status(fid):
    s, f, _ = kit.web("GET", f"/flats/{fid}")
    return [f.get("flat_number"), f.get("status")]


async def finish(pg, name):
    seen = None
    for _ in range(80):
        seen = seen or await text(pg, "life-checking")
        if await text(pg, "life-done") or await text(pg, "life-error"):
            break
        await pg.wait_for_timeout(250)
    await pg.wait_for_timeout(1200)
    await shot(pg, f"{name}_done")
    return {"checking_shown": seen, "done": await text(pg, "life-done"), "error": await text(pg, "life-error")}


async def main():
    before6, before7 = flat_of(T6), flat_of(T7)
    out["before"] = [before6, before7]
    async with inside("owner") as pg:
        posts = []
        pg.on("request", lambda r: r.method == "POST" and ("/transfer" in r.url or "/swap" in r.url) and posts.append({"path": r.url.split("/v1")[1], "key": r.headers.get("idempotency-key")}))
        # 1) transfer, Confirm tapped twice
        await action(pg, T6, "transfer", "jrn1105_transfer")
        await pg.wait_for_selector('[data-testid="sales-grid-flat-C-1202"]', timeout=40000)
        await pg.click('[data-testid="sales-grid-flat-C-1202"]')
        await pg.fill('[data-testid="life-reason"]', "AP-LC test: transfer from the app")
        await pg.wait_for_timeout(500)
        await shot(pg, "jrn1105_transfer_form")
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await shot(pg, "jrn1105_transfer_summary")
        await pg.click('[data-testid="life-confirm"]')
        await pg.click('[data-testid="life-confirm"]', force=True, timeout=3000)
        try:
            await pg.wait_for_selector('[data-testid="pin-sheet-input"]', timeout=2500)
        except Exception:
            out["second_tap_closed_pin_sheet"] = True  # the 2nd tap landed on the sheet's scrim: tap Confirm again
            await pg.click('[data-testid="life-confirm"]')
        await pin(pg)
        out["transfer_app"] = await finish(pg, "jrn1105_transfer")
        out["transfer_posts"] = list(posts)
        posts.clear()
        out["after_transfer"] = {"t6": flat_of(T6), "old_flat": flat_status(before6["flat_id"]), "new_flat": flat_status(C1202)}
        # 2) swap, the first answer dropped after the server has it
        dropped = {"n": 0}

        async def drop_once(route):
            if dropped["n"] == 0:
                dropped["n"] = 1
                await route.fetch()
                await route.abort("connectionreset")
            else:
                await route.continue_()

        await pg.route("**/swap", drop_once)
        await pg.click('[data-testid="life-done-back"]')
        await action(pg, T6, "transfer", "jrn1105_swap")
        await pg.click('[data-testid="life-transfer-mode-swap"]')
        await pg.fill('[data-testid="life-swap-search"]', "BK-2627-3381")
        await pg.wait_for_selector('[data-testid="life-swap-BK-2627-3381"]', timeout=30000)
        await pg.click('[data-testid="life-swap-BK-2627-3381"]')
        await pg.fill('[data-testid="life-reason"]', "AP-LC test: swap from the app")
        await shot(pg, "jrn1105_swap_form")
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await shot(pg, "jrn1105_swap_summary")
        await pg.click('[data-testid="life-confirm"]')
        await pin(pg)
        out["swap_app"] = await finish(pg, "jrn1105_swap")
        out["swap_posts"] = list(posts)
        posts.clear()
        out["after_swap"] = {"t6": flat_of(T6), "t7": flat_of(T7)}
        await pg.unroute("**/swap")
        # 3) SAME_FLAT: the website's own refusal, nothing written
        t7 = flat_of(T7)

        async def same_flat(route):
            body = json.loads(route.request.post_data or "{}")
            body["new_flat_id"] = t7["flat_id"]
            await route.continue_(post_data=json.dumps(body))

        await pg.route("**/transfer", same_flat)
        await pg.click('[data-testid="life-done-back"]')
        await action(pg, T7, "transfer", "jrn1105_sameflat")
        await pg.wait_for_selector('[data-testid="sales-grid-flat-C-1203"], [data-testid^="sales-grid-flat-"]', timeout=40000)
        free = await pg.query_selector('[data-testid^="sales-grid-flat-"]:not([aria-disabled="true"])')
        await free.click()
        await pg.fill('[data-testid="life-reason"]', "AP-LC test: same flat refusal")
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await pg.click('[data-testid="life-confirm"]')
        await pin(pg)
        out["same_flat_app"] = await finish(pg, "jrn1105_sameflat")
        out["same_flat_posts"] = list(posts)
        await pg.click('[data-testid="life-edit"]')
        await pg.wait_for_timeout(800)
        out["same_flat_form_kept_reason"] = await pg.input_value('[data-testid="life-reason"]')
        await shot(pg, "jrn1105_sameflat_form_kept")
    out["after_same_flat"] = {"t7": flat_of(T7)}
    json.dump(out, open("/app/mobile/qa/aplc/jrn1105.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str)[:5000])


run(main())
