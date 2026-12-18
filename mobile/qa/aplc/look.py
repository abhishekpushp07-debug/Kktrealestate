"""AP-LC look: each lifecycle sheet on a narrow phone (360), a phone (390, reduce-motion on) and a tablet (1024).
Read-only: forms are opened and filled, never sent."""
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import go, inside, run, shot, text  # noqa: E402

T5, T6 = "ca638587-71f5-418e-8001-395935a4ca5d", "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2"
FORMS = [("cancel", T6, {"life-reason": "Look check"}), ("transfer", T6, {"life-reason": "Look check"}),
         ("handover", T6, {}), ("waiver_request", T5, {"life-amount": "100", "life-reason": "Look check"}),
         ("pay_refund", None, {})]


async def main():
    for w, reduce in ((360, False), (390, True), (1024, False)):
        async with inside("owner", width=w, height=800, reduce=reduce) as pg:
            for k, bid, fill in FORMS:
                bid = bid or REAL_CANCELLED  # pay refund: a real cancelled booking with a refund due, the form only
                await go(pg, f"/life/{bid}?k={k}", "life-review")
                for tid, v in fill.items():
                    await pg.fill(f'[data-testid="{tid}"]', v)
                await pg.wait_for_timeout(1200)
                await shot(pg, f"look_{w}{'_reduce' if reduce else ''}_{k}")
                if not await text(pg, "life-why"):
                    await pg.click('[data-testid="life-review"]')
                    await pg.wait_for_selector('[data-testid="life-confirm"]')
                    await pg.wait_for_timeout(600)
                    await shot(pg, f"look_{w}{'_reduce' if reduce else ''}_{k}_summary")


REAL_CANCELLED = ""
if __name__ == "__main__":
    import kit
    s, b, _ = kit.app("GET", "/sales/bookings?search=BK-2526-3886&view=compact&limit=5")
    REAL_CANCELLED = b["items"][0]["id"]
    run(main())
