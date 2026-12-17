"""JRN-1104: ZZ App Test 4 — open Cancel, read the preview (= the website's), cancel with the PIN, then Pay refund
(NEFT, a reference, today) with the PIN. Website reads after each (Q-1671). Real writes: 1 cancel + 1 refund pay on
BK-2627-3378 only."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import action, inside, kit, pin, run, shot, text  # noqa: E402

T4 = "65e67e55-2486-4136-b4ba-4d987b0ca8fb"
out = {"booking": "BK-2627-3378"}


def via_rows(entity, eid, prefix):
    s, h, _ = kit.web("GET", f"/audit-logs/entity/{entity}/{eid}")
    return [{"action": x["action"], "via": (x.get("after") or {}).get("via") or x.get("via"), "ua": x.get("user_agent", "")[:30], "at": x["created_at"][:19]}
            for x in h["items"] if x["action"].startswith(prefix)]


async def main():
    async with inside("owner") as pg:
        await action(pg, T4, "cancel", "jrn1104_cancel")
        await pg.wait_for_selector('[data-testid="life-cancel-preview"]', timeout=30000)
        await pg.fill('[data-testid="life-reason"]', "AP-LC test: cancel from the app")
        await pg.wait_for_timeout(800)
        lines = [await text(pg, f"life-cancel-line-{i}") for i in range(8)]
        out["app_preview_lines"] = [x for x in lines if x]
        s, wp, _ = kit.web("GET", f"/bookings/{T4}/cancellation-preview")
        out["website_preview_lines"] = [f"{l['label']}\n{l['amount_paise']}" for l in wp["lines"]]
        out["website_preview_refund_paise"] = wp["refund_paise"]
        await shot(pg, "jrn1104_cancel_form")
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await shot(pg, "jrn1104_cancel_summary")
        await pg.click('[data-testid="life-confirm"]')
        await pg.wait_for_selector('[data-testid="pin-sheet-input"]')
        await shot(pg, "jrn1104_cancel_pin")
        await pin(pg)
        await pg.wait_for_selector('[data-testid="life-done"], [data-testid="life-error"]', timeout=60000)
        await pg.wait_for_timeout(1500)
        await shot(pg, "jrn1104_cancel_done")
        out["cancel_app"] = {"done": await text(pg, "life-done"), "error": await text(pg, "life-error")}
        if not out["cancel_app"]["done"]:
            return
        await pg.click('[data-testid="life-done-pay-refund"]')
        await pg.wait_for_selector('[data-testid="life-refund-row"]', timeout=40000)
        await pg.wait_for_timeout(800)
        bank = await pg.query_selector('[data-testid^="life-bank-"]')
        await bank.click()
        await pg.fill('[data-testid="life-reference"]', "AP-LC test refund")
        await shot(pg, "jrn1104_refund_form")
        await pg.click('[data-testid="life-review"]')
        await pg.wait_for_selector('[data-testid="life-confirm"]')
        await shot(pg, "jrn1104_refund_summary")
        await pg.click('[data-testid="life-confirm"]')
        await pin(pg)
        await pg.wait_for_selector('[data-testid="life-done"], [data-testid="life-error"]', timeout=60000)
        await pg.wait_for_timeout(1500)
        await shot(pg, "jrn1104_refund_done")
        out["refund_app"] = {"done": await text(pg, "life-done"), "error": await text(pg, "life-error")}
        await pg.click('[data-testid="life-done-back"]')
        await pg.wait_for_timeout(3000)
        await shot(pg, "jrn1104_booking_after")
        out["app_booking_header"] = await text(pg, "booking-header")
    s, b, _ = kit.web("GET", f"/bookings/{T4}")
    s, rf, _ = kit.web("GET", f"/bookings/{T4}/refunds")
    s, fl, _ = kit.web("GET", f"/flats/{b['flat_id']}")
    out["website"] = {
        "status": b["status"], "cancellation": b.get("cancellation"), "flat": [fl.get("flat_number"), fl.get("status")],
        "refunds": [{k: r.get(k) for k in ("refund_number", "status", "amount_total_paise", "paid_date", "mode", "reference")} for r in rf["items"]],
        "summary_due_paise": (b.get("summary") or {}).get("due_paise"),
        "history_booking": via_rows("booking", T4, "booking.cancel"),
        "history_refund": [via_rows("refund", r["id"], "refund") for r in rf["items"]],
    }
    json.dump(out, open("/app/mobile/qa/aplc/jrn1104.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str)[:4000])


run(main())
