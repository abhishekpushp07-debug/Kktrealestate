"""JRN-1109: refused actions — (1) other-charges demand on an already billed (v2) line through the app's own route
→ 409 ALREADY_DEMANDED; (2) the 422-invalid-body method on cancel and on complete (the body is changed in flight to
one the schema refuses before the handler, so nothing is written and the PIN stamp is kept). The form keeps its input.
JRN-1110: the company is locked (EL test lock code) while a lifecycle form is open; submit → the curtain, the local
data wiped, nothing written; then UNLOCK at once (10-digit code). Both recorded in test_data.md."""
import json
import re
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import booking, go, inside, kit, pin, run, shot, text  # noqa: E402

T5, T6 = "ca638587-71f5-418e-8001-395935a4ca5d", "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2"
out = {}
EL = re.search(r"lock code \*\*(\d{6})\*\*, unlock code \*\*(\d{10})\*\*", kit.CREDS)


def state(bid):
    s, b, _ = kit.web("GET", f"/bookings/{bid}")
    s, w, _ = kit.web("GET", f"/waivers?booking_id={bid}")
    return {"status": b["status"], "version": b["version"], "updated_at": b["updated_at"], "waivers": len(w["items"])}


async def submit(pg, name, with_pin=True):
    await pg.click('[data-testid="life-review"]')
    await pg.wait_for_selector('[data-testid="life-confirm"]')
    await pg.click('[data-testid="life-confirm"]')
    if with_pin:
        await pin(pg)
    await pg.wait_for_selector('[data-testid="life-done"], [data-testid="life-error"]', timeout=60000)
    await pg.wait_for_timeout(800)
    await shot(pg, name)
    err = await text(pg, "life-error")
    await pg.click('[data-testid="life-edit"]')
    await pg.wait_for_timeout(500)
    return err


async def main():
    s, b, _ = kit.app("GET", f"/sales/bookings/{T5}")
    line = next(x for x in b["other_charges"] if x.get("demanded_at"))
    async with inside("owner") as pg:
        posts = []
        pg.on("response", lambda r: r.request.method == "POST" and "/sales/" in r.url and posts.append([r.url.split("/v1")[1], r.status]))
        # (1) ALREADY_DEMANDED
        before = state(T5)
        await booking(pg, T5)
        await go(pg, f"/life/{T5}?k=charge&line={line['line_id']}", "life-review")
        await shot(pg, "jrn1109_charge_form")
        out["already_demanded"] = {"line": line["name"], "app_text": await submit(pg, "jrn1109_charge_refused"), "before": before, "after": state(T5)}
        # (2) 422 on cancel: the typed reason stays in the form
        async def bad_reason(route):
            body = json.loads(route.request.post_data or "{}")
            body["reason"] = "x"
            await route.continue_(post_data=json.dumps(body))

        await pg.route("**/cancel", bad_reason)
        before = state(T6)
        await go(pg, f"/life/{T6}?k=cancel", "life-review")
        await pg.fill('[data-testid="life-reason"]', "AP-LC test: 422 method (never sent as typed)")
        err = await submit(pg, "jrn1109_cancel_422")  # the app takes the PIN first; the server refuses the body before spending it
        out["cancel_422"] = {"app_text": err, "form_reason_kept": await pg.input_value('[data-testid="life-reason"]'), "before": before, "after": state(T6)}
        await shot(pg, "jrn1109_cancel_422_form_kept")
        # (3) 422 on complete
        async def bad_version(route):
            await route.continue_(post_data=json.dumps({"version": "x"}))

        await pg.route("**/complete", bad_version)
        await go(pg, f"/life/{T6}?k=handover", "life-review")
        out["complete_422"] = {"app_text": await submit(pg, "jrn1109_complete_422"), "after": state(T6)}
        out["posts"] = list(posts)
        # JRN-1110: lock while the form is open, then submit
        before = state(T5)
        await go(pg, f"/life/{T5}?k=waiver_request", "life-review")
        await pg.fill('[data-testid="life-amount"]', "100")
        await pg.fill('[data-testid="life-reason"]', "AP-LC test: lock mid-form")
        s1, l1, _ = kit.call("POST", f"{kit.BASE}/auth/staff/login", {"code": "", "phone": "", "pin": EL.group(1)})
        out["lock"] = {"http": s1, "code": (l1 or {}).get("code") if isinstance(l1, dict) else None}
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await pg.click('[data-testid="life-confirm"]')
        try:
            await pg.wait_for_selector('[data-testid="pin-sheet-input"]', timeout=8000)
            await pin(pg)
        except Exception:
            pass
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=40000)
        await pg.wait_for_timeout(1500)
        await shot(pg, "jrn1110_curtain")
        ls = await pg.evaluate("() => Object.keys(localStorage)")
        out["jrn1110"] = {"cover": True, "life_screen_left": await pg.query_selector('[data-testid="life-screen"]') is not None,
                          "local_keys": ls, "server_before": before}
    s2, l2, _ = kit.call("POST", f"{kit.BASE}/auth/staff/login", {"code": "", "phone": "", "pin": EL.group(2)})
    s3, ls3, _ = kit.app("GET", "/lock-state")
    out["unlock"] = {"http": s2, "body": l2, "lock_state_after": ls3}
    out["jrn1110"]["server_after_unlock"] = state(T5)
    json.dump(out, open("/app/mobile/qa/aplc/jrn1109_1110.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str)[:5000])


async def safe():
    try:
        await main()
    finally:  # never leave the company locked
        s, ls, _ = kit.app("GET", "/lock-state")
        if s == 200 and ls.get("locked"):
            kit.call("POST", f"{kit.BASE}/auth/staff/login", {"code": "", "phone": "", "pin": EL.group(2)})
            print("unlocked in finally")


run(safe())
