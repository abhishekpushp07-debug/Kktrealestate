"""JRN-1103 (+ JRN-1108 / Q-1672): ZZ App Test 5 — mark the agreement signed (double tap on Confirm), then correct the
signed date with the answer dropped right after the server got it (the app must say Checking… and resend ONE key).
Then the website's own reads (Q-1671). Real writes: 1 agreement-signed + 1 correct on BK-2627-3379 only."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import action, inside, kit, pin, run, shot, text  # noqa: E402

T5 = "ca638587-71f5-418e-8001-395935a4ca5d"
out = {"booking": "BK-2627-3379"}


async def main():
    async with inside("owner") as pg:
        posts = []
        pg.on("request", lambda r: r.method == "POST" and "/agreement-signed" in r.url and posts.append({"url": r.url.split("/v1")[1], "key": r.headers.get("idempotency-key")}))
        # 1) mark signed — Confirm tapped twice
        await action(pg, T5, "agreement_signed", "jrn1103_signed")
        await shot(pg, "jrn1103_signed_form")
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await shot(pg, "jrn1103_signed_summary")
        await pg.dblclick('[data-testid="life-confirm"]')
        await pg.click('[data-testid="life-confirm"]', force=True)
        await pg.wait_for_selector('[data-testid="pin-sheet-input"]')
        await shot(pg, "jrn1103_signed_pin")
        await pin(pg)
        await pg.wait_for_selector('[data-testid="life-done"], [data-testid="life-error"]', timeout=60000)
        await pg.wait_for_timeout(1500)
        await shot(pg, "jrn1103_signed_done")
        out["signed"] = {"app": await text(pg, "life-done"), "error": await text(pg, "life-error"), "posts": list(posts)}
        posts.clear()
        # 2) correct — the first answer is dropped after the server has it
        dropped = {"n": 0}

        async def drop_once(route):
            if dropped["n"] == 0:
                dropped["n"] = 1
                await route.fetch()  # the server receives and saves it
                await route.abort("connectionreset")  # …the phone never hears back
            else:
                await route.continue_()

        await pg.route("**/agreement-signed/correct", drop_once)
        await pg.click('[data-testid="life-done-back"]')
        await action(pg, T5, "correct_signed", "jrn1103_correct")
        await pg.fill('[data-testid="life-reason"]', "AP-LC test: correct signed date")
        await shot(pg, "jrn1103_correct_form")
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await shot(pg, "jrn1103_correct_summary")
        await pg.click('[data-testid="life-confirm"]')
        await pin(pg)
        seen = None
        for _ in range(40):
            seen = seen or await text(pg, "life-checking")
            if await text(pg, "life-done") or await text(pg, "life-error"):
                break
            await pg.wait_for_timeout(250)
        await pg.wait_for_timeout(1200)
        await shot(pg, "jrn1103_correct_done")
        out["correct"] = {"checking_shown": seen, "app": await text(pg, "life-done"), "error": await text(pg, "life-error"), "posts": list(posts)}
        await pg.click('[data-testid="life-done-back"]')
        await pg.wait_for_timeout(2500)
        await shot(pg, "jrn1103_booking_after")
    # Q-1671: the website's own reads
    s, b, _ = kit.web("GET", f"/bookings/{T5}")
    s2, a, _ = kit.web("GET", f"/bookings/{T5}/agreement")
    s3, h, _ = kit.web("GET", f"/audit-logs/entity/booking/{T5}")
    rows = [x for x in h["items"] if x["action"].startswith("booking.agreement_signed")]
    out["website"] = {
        "plan_acceptance": b.get("plan_acceptance"), "agreement_revisions": b.get("agreement_revisions"),
        "agreement_card_status": a.get("status"),
        "history": [{"action": x["action"], "via": (x.get("after") or {}).get("via"), "at": x["created_at"]} for x in rows],
    }
    s4, ap, _ = kit.app("GET", f"/sales/bookings/{T5}")
    out["app_read_after"] = {"plan_acceptance": ap.get("plan_acceptance")}
    json.dump(out, open("/app/mobile/qa/aplc/jrn1103.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str)[:3500])


run(main())
