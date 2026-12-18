"""Q-1673 (+ JRN-1107): the offered actions / buttons in the app vs the website, read-only, for the Owner and Sales NoP5,
over ZZ App Test 4–7 + 3 real bookings (Active with an approved waiver, Cancelled with a refund due, Completed).
App: what the screen offers (Actions sheet rows that open a form = state "Open"; panel buttons by testID).
Website: the same person's website reads (/api/bookings/{id}/bundle, /api/waivers, /api/auth/me) through the website
pages' own conditions (BookingMore / MainAction / RefundsTab canPay / BookingDetail canComplete / WaiversPanel can() /
the charges "Bill now"). revise / change_plan: "Use the website for this" by decision (counted apart)."""
import json
import re
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import booking, inside, kit, run, shot  # noqa: E402

ZZ = ["65e67e55-2486-4136-b4ba-4d987b0ca8fb", "ca638587-71f5-418e-8001-395935a4ca5d", "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2", "693ac3e7-becb-47aa-989b-6dc6572cf86f"]
REAL = ["BK-2526-3872", "BK-2526-3886", "BK-2526-3853"]
DECIDED = {"revise", "change_plan"}


def real_ids(who):
    out = []
    for no in REAL:
        s, b, _ = kit.app("GET", f"/sales/bookings?search={no}&view=compact&limit=5", who=who)
        out += [x["id"] for x in b["items"] if x["booking_number"] == no]
    return out


def website(bid, who, me):
    s, bu, _ = kit.web("GET", f"/bookings/{bid}/bundle", who=who)
    b, a = bu["booking"], (bu.get("actions") or {}).get("actions", {})
    perms, owner = set(me["permissions"]), me.get("role_name") == "Super Admin"
    can = perms.__contains__
    sm = b.get("summary") or {}
    signed = bool((b.get("plan_acceptance") or {}).get("marked_at"))
    off = set()
    for k, why in a.items():
        if why is not None or k in DECIDED or k == "print":
            continue
        if k == "record_payment" and b["status"] != "Active":
            continue
        if k == "agreement_signed" and (signed or b.get("billing_rule") == "p5_first"):
            continue
        if k == "correct_signed" and not signed:
            continue
        if k == "handover" and not (b["status"] == "Active" and can("sales.booking.edit") and b.get("construction_percent", 0) >= 100
                                    and sm.get("due", 0) <= 0 and sm.get("other_charges_due", 0) <= 0):
            continue
        if k == "pay_refund" and not can("finance.refund.pay"):
            continue
        off.add(f"action:{k}")
    if can("finance.waiver.view"):
        s, w, _ = kit.web("GET", f"/waivers?booking_id={bid}", who=who)
        if can("finance.waiver.request") and b["status"] == "Active":
            off.add("waiver:request")
        for x in w.get("items", []):
            if x["status"] == "Pending" and can("finance.waiver.approve"):
                off |= {f"waiver:approve:{x['waiver_number']}", f"waiver:reject:{x['waiver_number']}"}
            if x["status"] == "Approved" and owner:
                off.add(f"waiver:cancel:{x['waiver_number']}")
    for ln in b.get("other_charges") or []:
        if not ln.get("demanded_at") and b["status"] == "Active" and can("sales.booking.edit"):
            off.add(f"charge:{ln['line_id']}")
    return b["booking_number"], off, {k: v for k, v in a.items()}


async def app_offered(pg, bid, name):
    await booking(pg, bid)
    ids = await pg.eval_on_selector_all("[data-testid]", "els => els.map(e => e.getAttribute('data-testid'))")
    off = set()
    for t in ids:
        if t == "booking-waiver-request":
            off.add("waiver:request")
        m = re.match(r"booking-waiver-(approve|reject|cancel)-(WV-[\d-]+)$", t)
        if m:
            off.add(f"waiver:{m.group(1)}:{m.group(2)}")
        m = re.match(r"booking-charge-raise-(.+)$", t)
        if m:
            off.add(f"charge:{m.group(1)}")
    await pg.click('[data-testid="booking-actions-button"]')
    await pg.wait_for_selector('[data-testid="booking-actions-sheet"]')
    await pg.wait_for_timeout(900)
    await shot(pg, name)
    rows = await pg.eval_on_selector_all('[data-testid$="-state"]', "els => els.map(e => [e.getAttribute('data-testid'), e.innerText])")
    shown = {}
    for t, txt in rows:
        k = t[len("booking-action-"):-len("-state")]
        shown[k] = txt
        if txt == "Open":
            off.add(f"action:{k}")
    await pg.keyboard.press("Escape")
    return off, shown


async def main():
    res = {"rows": [], "differences": 0}
    for who in ("owner", "nop5"):
        s, me, _ = kit.call("GET", f"{kit.BASE}/auth/me", token=kit.web_token(who))
        me = {"permissions": me.get("permissions") or [], "role_name": me.get("role_name")}
        async with inside(who) as pg:
            for bid in ZZ + real_ids(who):
                no, web, actions = website(bid, who, me)
                app, shown = await app_offered(pg, bid, f"q1673_{who}_{no}")
                diff = sorted(app ^ web)
                res["differences"] += len(diff)
                res["rows"].append({"who": who, "booking": no, "app": sorted(app), "website": sorted(web), "diff": diff,
                                    "reasons_shown": {k: v for k, v in shown.items() if actions.get(k)},
                                    "website_only_by_decision": [k for k in DECIDED if actions.get(k) is None]})
                await pg.reload()
                await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
                await pg.click('[data-testid="cover-surface"]', force=True)
                await pg.keyboard.type(kit._who(who)["pin"], delay=50)
                await pg.wait_for_timeout(2500)
    json.dump(res, open("/app/mobile/qa/aplc/q1673.json", "w"), indent=1)
    for r in res["rows"]:
        print(r["who"], r["booking"], "diff", r["diff"], "| app", r["app"][:6], "| reasons", list(r["reasons_shown"].items())[:3])
    print("differences", res["differences"])


run(main())
