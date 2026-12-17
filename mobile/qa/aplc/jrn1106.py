"""JRN-1106: ZZ App Test 5 waivers. (a) the Owner requests in the app → the PIN sheet appears, it self-approves (WV + CN),
the credit note PDF opens; (b) a non-owner with the right (accounts@kkt.in, **website**, the only way: no linked phone
of a non-owner has finance.waiver.request) requests → the Owner approves in the app (+PIN) → CN; (c) another website
request → the Owner rejects in the app (no PIN); (d) the Owner cancels the approved (a) in the app (+PIN).
Dues (website reads) are taken before and after each step. Real writes: 3 requests, 1 approve, 1 reject, 1 cancel."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import booking, inside, kit, pin, run, shot, text  # noqa: E402

T5 = "ca638587-71f5-418e-8001-395935a4ca5d"
out = {"booking": "BK-2627-3379", "steps": []}


def dues():
    s, b, _ = kit.web("GET", f"/bookings/{T5}")
    m = b["summary"]
    return {"account_due_paise": m["account_due_paise"], "due_paise": m["due_paise"], "other_charges_due_paise": m["other_charges_due_paise"], "version": b["version"]}


def waivers():
    s, w, _ = kit.web("GET", f"/waivers?booking_id={T5}")
    return [{k: x.get(k) for k in ("waiver_number", "status", "amount_paise", "cn_number", "self_approved", "requested_by_name")} for x in w["items"]]


def web_request(amount, reason):
    t = kit.email_token("accounts@kkt.in")
    s, b, _ = kit.call("POST", f"{kit.BASE}/waivers", {"booking_id": T5, "target": {"kind": "share", "share": "Account"}, "amount": amount, "reason": reason}, token=t)
    return s, b.get("waiver_number"), b.get("status")


async def run_life(pg, name, open_tid, fill=None, with_pin=True):
    await booking(pg, T5)
    await pg.wait_for_selector(f'[data-testid="{open_tid}"]', timeout=30000)
    await pg.click(f'[data-testid="{open_tid}"]')
    await pg.wait_for_selector('[data-testid="life-review"]', timeout=30000)
    await pg.wait_for_timeout(600)
    for tid, v in (fill or {}).items():
        await pg.fill(f'[data-testid="{tid}"]', v)
    await shot(pg, f"{name}_form")
    await pg.click('[data-testid="life-review"]')
    await pg.wait_for_selector('[data-testid="life-confirm"]')
    await shot(pg, f"{name}_summary")
    await pg.click('[data-testid="life-confirm"]')
    sheet = False
    if with_pin:
        await pg.wait_for_selector('[data-testid="pin-sheet-input"]', timeout=20000)
        await shot(pg, f"{name}_pin")
        sheet = True
        await pin(pg)
    await pg.wait_for_selector('[data-testid="life-done"], [data-testid="life-error"]', timeout=60000)
    await pg.wait_for_timeout(1200)
    await shot(pg, f"{name}_done")
    return {"pin_sheet": sheet, "done": await text(pg, "life-done"), "error": await text(pg, "life-error")}


async def main():
    async with inside("owner") as pg:
        d0 = dues()
        r = await run_life(pg, "jrn1106_a_request", "booking-waiver-request", {"life-amount": "500", "life-reason": "AP-LC test: owner waiver"})
        # the credit note opens through the documents route
        cn_open = None
        el = await pg.query_selector('[data-testid^="booking-doc-cn-"][data-testid$="-open"]')
        if el:
            async with pg.expect_download(timeout=30000) as dl:
                await el.click()
            f = await dl.value
            path = await f.path()
            cn_open = {"name": f.suggested_filename, "pdf": open(path, "rb").read(5) == b"%PDF-"}
            await pg.wait_for_timeout(800)
            await shot(pg, "jrn1106_a_cn_open")
        out["steps"].append({"step": "a app owner request", "app": r, "cn_pdf": cn_open, "dues_before": d0, "dues_after": dues(), "waivers": waivers()})
        d1 = dues()
        s, no_b, st = web_request(300, "AP-LC test: website request to approve")
        out["steps"].append({"step": "b0 website request (accounts)", "http": s, "number": no_b, "status": st, "dues_before": d1, "dues_after": dues()})
        d2 = dues()
        r = await run_life(pg, "jrn1106_b_approve", f"booking-waiver-approve-{no_b}")
        out["steps"].append({"step": "b app owner approve", "waiver": no_b, "app": r, "dues_before": d2, "dues_after": dues(), "waivers": waivers()})
        s, no_c, st = web_request(200, "AP-LC test: website request to reject")
        d3 = dues()
        out["steps"].append({"step": "c0 website request (accounts)", "http": s, "number": no_c, "status": st})
        r = await run_life(pg, "jrn1106_c_reject", f"booking-waiver-reject-{no_c}", {"life-reason": "AP-LC test: reject"}, with_pin=False)
        out["steps"].append({"step": "c app owner reject", "waiver": no_c, "app": r, "dues_before": d3, "dues_after": dues(), "waivers": waivers()})
        no_a = next(w["waiver_number"] for w in waivers() if w["self_approved"])
        d4 = dues()
        r = await run_life(pg, "jrn1106_d_cancel", f"booking-waiver-cancel-{no_a}", {"life-reason": "AP-LC test: cancel approved waiver"})
        out["steps"].append({"step": "d app owner cancel", "waiver": no_a, "app": r, "dues_before": d4, "dues_after": dues(), "waivers": waivers()})
        await booking(pg, T5)
        await pg.wait_for_selector('[data-testid="booking-waivers"]')
        await pg.eval_on_selector('[data-testid="booking-waivers"]', "e => e.scrollIntoView()")
        await pg.wait_for_timeout(800)
        await shot(pg, "jrn1106_panel_after")
    json.dump(out, open("/app/mobile/qa/aplc/jrn1106.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str)[:6000])


run(main())
