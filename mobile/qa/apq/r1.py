"""AP-LC-r1 (JRN-1111, JRN-1112 part 2, JRN-1113), read-only.
JRN-1111: the Owner never has a Pending own request (it self-approves) and the website never greys Approve for the
owner (`!owner`), so the rule is shown on ZZ 5 through the app's own reads changed in the browser only (route
fulfil; nothing is sent to the server): /me says a non-owner approver (role "Accounts", user_id = accounts@kkt.in's id,
the Owner's rights kept), and the waivers read shows WV-2627-0107 (requested by accounts) and WV-2627-0108 (marked as
requested by someone else) as Pending. Expected: 0107 Approve greyed + "You cannot approve your own request", 0108
Approve active. Then the real reads: the Owner sees no greyed Approve (as the website).
JRN-1112: the Actions sheet on ZZ 4–7 shows AGR1's reason for agreement_signed with no button.
JRN-1113: ZZ 6 / 7's flat label (app) vs the flat that points at the booking (website /flats/{flat_id})."""
import json
import re
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import booking, inside, kit, run, shot, text  # noqa: E402

OUT = "/app/mobile/qa/apq"
T4, T5, T6, T7 = ("65e67e55-2486-4136-b4ba-4d987b0ca8fb", "ca638587-71f5-418e-8001-395935a4ca5d",
                  "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2", "693ac3e7-becb-47aa-989b-6dc6572cf86f")
res = {}


async def snap(pg, name):
    await pg.screenshot(path=f"{OUT}/{name}.jpeg", quality=60, type="jpeg")


async def main():
    s, w, _ = kit.app("GET", f"/sales/waivers?booking_id={T5}")
    acc = next(x["requested_by"] for x in w["items"] if x["waiver_number"] == "WV-2627-0107")
    async with inside("owner") as pg:
        # JRN-1112 / AGR1 and JRN-1113 / TRF1 on the real reads
        res["agr1"], res["trf1"] = {}, {}
        for bid in (T4, T5, T6, T7):
            await booking(pg, bid)
            hero = await text(pg, "booking-header")
            await pg.click('[data-testid="booking-actions-button"]')
            await pg.wait_for_selector('[data-testid="booking-actions-sheet"]')
            await pg.wait_for_timeout(700)
            await snap(pg, f"r1_actions_{bid[:8]}")
            res["agr1"][bid[:8]] = {"agreement_signed": await text(pg, "booking-action-agreement_signed-state"),
                                    "button": await text(pg, "booking-action-agreement_signed-state") == "Open"}
            await pg.keyboard.press("Escape")
            if bid in (T6, T7):
                s, b, _ = kit.web("GET", f"/bookings/{bid}")
                s, f, _ = kit.web("GET", f"/flats/{b['flat_id']}")
                res["trf1"][b["booking_number"]] = {"app_header": hero, "website_label": b["flat_snapshot"]["flat_number"],
                                                     "flat_holding_it": f["flat_number"], "flat_points_back": f.get("booking_id") == bid}
        # the Owner's own view of ZZ 5's waivers (real reads): no greyed Approve anywhere
        await booking(pg, T5)
        ids = await pg.eval_on_selector_all("[data-testid^='booking-waiver-own-']", "e => e.map(x => x.getAttribute('data-testid'))")
        res["owner_real"] = {"greyed": ids, "statuses": [(x["waiver_number"], x["status"]) for x in w["items"]]}

        # JRN-1111: the reads changed in the browser only
        async def me(route):
            r = await route.fetch()
            body = await r.json()
            body.update(role="Accounts", user_id=acc)
            await route.fulfill(response=r, json=body)

        async def waivers(route):
            r = await route.fetch()
            body = await r.json()
            for x in body["items"]:
                if x["waiver_number"] in ("WV-2627-0107", "WV-2627-0108"):
                    x.update(status="Pending", cn_number=None)
                if x["waiver_number"] == "WV-2627-0108":
                    x["requested_by"] = "someone-else"
            await route.fulfill(response=r, json=body)

        await pg.route(re.compile(r"/owner-app/v1/me$"), me)
        await pg.route(re.compile(r"/owner-app/v1/sales/waivers\?booking_id="), waivers)
        await booking(pg, T5)
        await pg.wait_for_selector('[data-testid="booking-waiver-WV-2627-0107"]', timeout=30000)
        await pg.eval_on_selector('[data-testid="booking-waivers"]', "e => e.scrollIntoView()")
        await pg.wait_for_timeout(800)
        await snap(pg, "r1_jrn1111_greyed")
        a7 = await pg.query_selector('[data-testid="booking-waiver-approve-WV-2627-0107"]')
        a8 = await pg.query_selector('[data-testid="booking-waiver-approve-WV-2627-0108"]')
        res["jrn1111"] = {
            "WV-2627-0107 (own)": {"aria_disabled": await a7.get_attribute("aria-disabled"), "words": await text(pg, "booking-waiver-own-WV-2627-0107")},
            "WV-2627-0108 (other)": {"aria_disabled": await a8.get_attribute("aria-disabled"), "words": await text(pg, "booking-waiver-own-WV-2627-0108")},
        }
        await a7.click(force=True)  # greyed: nothing opens
        await pg.wait_for_timeout(800)
        res["jrn1111"]["own_tap_opened_form"] = await pg.query_selector('[data-testid="life-screen"]') is not None
    json.dump(res, open(f"{OUT}/r1.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


run(main())
