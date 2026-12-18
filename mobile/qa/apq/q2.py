"""AP-Q2 (JRN-1115): the wizard opened by a direct link (no flat number in the link) → Confirm's "Flat" line, never
pressing Confirm; then the same flat opened as the grid opens it (with the card's number) for comparison. Read-only:
the wizard's price POST is a read (the website's price card); nothing is booked."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import go, inside, kit, run, text  # noqa: E402

FLAT = "fae3cd2d-1831-4da1-be4e-5b8ea3333b6e"  # C-1102, Available
res = {}


async def to_confirm(pg, path, name):
    await go(pg, path, "book-who-search")
    await pg.fill('[data-testid="book-who-search"]', "ZZ App")
    hit = await pg.wait_for_selector('[data-testid^="book-who-hit-"]', timeout=30000)
    await hit.click()
    await pg.click('[data-testid="book-next"]')
    await pg.wait_for_selector('[data-testid="book-agreed"]', timeout=40000)
    await pg.wait_for_timeout(1200)
    ph = await pg.get_attribute('[data-testid="book-agreed"]', "placeholder")
    await pg.fill('[data-testid="book-agreed"]', ph.split("₹")[1].rstrip(")").replace(",", ""))
    await pg.wait_for_timeout(1500)
    plan = await pg.query_selector('[data-testid^="book-plan-"]')
    if plan:
        await plan.click()
    await pg.click('[data-testid="book-next"]')
    await pg.wait_for_selector('[data-testid="book-sum-flat"]', timeout=30000)
    await pg.wait_for_timeout(1500)
    await pg.screenshot(path=f"/app/mobile/qa/apq/{name}.jpeg", quality=60, type="jpeg")
    return await text(pg, "book-sum-flat")


async def main():
    s, card, _ = kit.app("GET", f"/sales/flats/{FLAT}/card")
    res["server_card_flat_number"] = card["flat_number"]
    async with inside("owner") as pg:
        posts = []
        pg.on("request", lambda r: r.method == "POST" and "/sales/bookings" in r.url and "breakdown" not in r.url and posts.append(r.url))
        res["direct_link"] = await to_confirm(pg, f"/book/{FLAT}", "q2_direct_link_confirm")
        res["booking_posts"] = posts
    async with inside("owner") as pg:  # a fresh session: the grid's way in (the card's number in the link)
        pg.on("request", lambda r: r.method == "POST" and "/sales/bookings" in r.url and "breakdown" not in r.url and posts.append(r.url))
        res["as_from_grid"] = await to_confirm(pg, f"/book/{FLAT}?number={card['flat_number']}", "q2_from_grid_confirm")
    res["pass"] = res["direct_link"] == res["as_from_grid"] == card["flat_number"] and not posts
    json.dump(res, open("/app/mobile/qa/apq/q2.json", "w"), indent=1)
    print(res)


run(main())
