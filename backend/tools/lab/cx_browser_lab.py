"""Phase CX browser lab (scratch servers only): JRN-605/606/607/608/614/616/617/619/621, Q-226 shown copy, Q-227 screenshots,
the frame's sandbox against SitePe's page (scripts, its own session POST, a PDF download), and every captured browser answer
for the key (Q-219). billpe.com is mapped to 127.0.0.1 inside this browser only (frame mode); 127.0.0.1 is new-tab mode.
python tools/lab/cx_browser_lab.py --port 8098 --nokey-port 8099 --standin http://127.0.0.1:8097 --key-file K --shots DIR --out F.json"""

import argparse
import asyncio
import json
import os
import sys

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from tools import _env  # noqa: E402

OWNER = "tscheck.b2owner@kkt.in"
COPY = [
    ("revoked", "SitePe did not accept BillPe's key. Ask the Owner for a new key."),
    ("closed", "SitePe has closed Site Reports for now."),
    ("no_site", "SitePe has no site for KKT yet."),
    ("no_report", "None of your Site Reports is turned on at SitePe yet. Ask the Owner."),
    ("bad_id", "Site Reports setup needs a fix. Ask the Owner."),
    ("busy", "Too many opens this minute. Please try again in a minute."),
    ("error", "SitePe is not answering. Please try again later."),
    ("hang", "SitePe is not answering. Please try again later."),
]
LAYOUT = """() => {
  const f = document.querySelector('[data-testid="site-reports-frame"]');
  const b = document.querySelector('[data-testid="site-reports-bar"]');
  const fr = f && f.getBoundingClientRect(), br = b && b.getBoundingClientRect(), se = document.scrollingElement;
  const scrollers = [...document.querySelectorAll('*')].filter(e => {
    const s = getComputedStyle(e); return /(auto|scroll)/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 1;
  }).map(e => e.dataset.testid || e.tagName);
  return {vw: innerWidth, vh: innerHeight, page_scroll: se.scrollHeight > innerHeight + 1, scrollers,
          bar_visible: !!br && br.top >= 0 && br.bottom <= innerHeight,
          frame: fr && {top: Math.round(fr.top), bottom: Math.round(fr.bottom), h: Math.round(fr.height)},
          frame_fits: !!fr && fr.bottom <= innerHeight && fr.right <= innerWidth && fr.left >= 0 && fr.height > innerHeight * 0.5,
          sandbox: f && f.getAttribute('sandbox'), allow: f && f.getAttribute('allow')};
}"""


async def main():
    ap = argparse.ArgumentParser()
    for a in ("--port", "--nokey-port", "--standin", "--key-file", "--shots", "--out"):
        ap.add_argument(a, required=True)
    x = ap.parse_args()
    from playwright.async_api import async_playwright

    pw_, key, S = _env.TEST_PASSWORD, open(x.key_file).read().strip(), x.standin
    os.makedirs(x.shots, exist_ok=True)
    rep, bodies = {"checks": {}, "shots": []}, []

    def ok(name, cond, info=None):
        rep["checks"][name] = {"pass": bool(cond), **({"info": info} if info is not None else {})}
        print(
            ("PASS " if cond else "FAIL ") + name,
            "" if info is None else json.dumps(info, default=str)[:400],
            flush=True,
        )

    def opens():
        return [c for c in requests.get(S + "/lab/calls", timeout=10).json()["calls"] if c["path"] == "open-link"]

    def stand(**kw):
        requests.post(S + "/lab/set", json=kw, timeout=10)

    async def grab(resp):
        try:
            bodies.append((await resp.text()) + json.dumps(await resp.all_headers()))
        except Exception:
            pass

    async def session(br, web, mail, vw=1440, vh=900, staff=None):
        ctx = await br.new_context(viewport={"width": vw, "height": vh}, accept_downloads=True)
        pg = await ctx.new_page()
        pg.on("response", lambda r: asyncio.ensure_future(grab(r)))
        await pg.goto(f"{web}/login", wait_until="networkidle")
        if staff:
            code, phone, pin = staff
            for t in ("login-tab-staff", "login-staff-tab", "staff-tab"):
                if await pg.locator(f'[data-testid="{t}"]').count():
                    await pg.click(f'[data-testid="{t}"]')
            await pg.fill('[data-testid="staff-login-code"]', code)
            await pg.fill('[data-testid="staff-login-phone"]', phone)
            await pg.fill('[data-testid="staff-login-pin"]', pin)
            await pg.click('[data-testid="staff-login-submit"]')
        else:
            if not await pg.locator('[data-testid="login-email-input"]').is_visible():
                await pg.get_by_role("tab", name="Email").click()
            await pg.fill('[data-testid="login-email-input"]', mail)
            await pg.fill('[data-testid="login-password-input"]', pw_)
            await pg.click('[data-testid="login-submit-button"]')
        await pg.wait_for_url(lambda u: "/login" not in u, timeout=30000)
        await pg.wait_for_load_state("networkidle")
        return ctx, pg

    async def shot(pg, name):
        p = os.path.join(x.shots, f"{name}.png")
        await pg.screenshot(path=p)
        rep["shots"].append(p)

    frame_web, tab_web, nokey_web = (
        f"http://billpe.com:{x.port}",
        f"http://127.0.0.1:{x.port}",
        f"http://127.0.0.1:{x.nokey_port}",
    )
    async with async_playwright() as p:
        br = await p.chromium.launch(
            args=["--host-resolver-rules=MAP billpe.com 127.0.0.1,MAP www.billpe.com 127.0.0.1"]
        )
        stand(answer="ok", drop=[], per_minute=10000)

        # JRN-605 frame mode on billpe.com, 1440 px
        ctx, pg = await session(br, frame_web, OWNER)
        n = len(opens())
        await pg.click('[data-testid="nav-site-reports"]')
        await pg.wait_for_selector('[data-testid="site-reports-frame"]')
        fr = pg.frame_locator('[data-testid="site-reports-frame"]')
        await fr.locator('[data-testid="cp-sites"]').wait_for(timeout=20000)
        head = await fr.locator('[data-testid="cp-header"]').inner_text()
        lay = await pg.evaluate(LAYOUT)
        await shot(pg, "cx_frame_1440")
        ok("JRN-605 frame mode: bar + SitePe page (Read only, Live) fills the screen, one open-link call",
           "read only" in head.lower() and "live" in head.lower() and len(opens()) == n + 1
           and lay["frame_fits"] and lay["bar_visible"] and not lay["page_scroll"],
           {"header": head, "layout": lay})  # fmt: skip
        ok(
            "frame sandbox fits SitePe's page: scripts + its session POST ran (sites shown)",
            lay["sandbox"] == "allow-scripts allow-same-origin allow-forms allow-downloads",
            lay["sandbox"],
        )
        got = []
        pg.on("download", lambda d: got.append(d.suggested_filename))
        await fr.locator('[data-testid="cp-book-download-2026-11"]').wait_for(timeout=20000)
        await pg.wait_for_timeout(1000)
        await fr.locator('[data-testid="cp-book-download-2026-11"]').click()
        for _ in range(60):
            if got:
                break
            await pg.wait_for_timeout(500)
        ok("frame sandbox: SitePe's PDF download saves", got and got[0].endswith(".pdf"), got)

        # JRN-607: Reload, then Open in new tab → 2 more calls, each a different url; nothing stored in the browser
        u1 = opens()[-1]["url"]
        await pg.click('[data-testid="site-reports-reload"]')
        await fr.locator('[data-testid="cp-sites"]').wait_for(timeout=20000)
        async with pg.context.expect_page() as newp:
            await pg.click('[data-testid="site-reports-open-tab"]')
        tab = await newp.value
        await tab.wait_for_url(lambda u: "/api/client-portal/app" in u, timeout=20000)
        await tab.locator('[data-testid="cp-sites"]').wait_for(timeout=20000)
        urls = [c["url"] for c in opens()[-3:]]
        store = await pg.evaluate(
            "() => JSON.stringify({...localStorage}) + JSON.stringify({...sessionStorage}) + document.cookie"
        )
        ok("JRN-607 Reload + Open in new tab: 2 more calls, 3 different urls, none kept by BillPe's page",
           len(opens()) == n + 3 and len(set(urls)) == 3 and urls[0] == u1
           and not any(u.split("c=")[1] in store for u in urls), {"calls": len(opens()) - n})  # fmt: skip
        await tab.close()

        # Q-226 shown copy (frame page): each SitePe answer → the exact English on BillPe
        shown = []
        for answer, want in COPY:
            stand(answer=answer)
            await pg.click('[data-testid="site-reports-reload"]')
            el = pg.locator('[data-testid="site-reports-error"]')
            await el.wait_for(timeout=25000)
            t = (await el.inner_text()).strip()
            shown.append({"answer": answer, "shown": t, "pass": t == want})
            if answer == "no_report":
                await shot(pg, "cx_error_no_report_1440")
        stand(answer="ok")
        rep["q226"] = shown
        ok("Q-226 browser: every SitePe answer shows the exact copy", all(s["pass"] for s in shown), shown)

        # JRN-608: the Reports card, same as the menu item
        await pg.goto(f"{frame_web}/reports", wait_until="networkidle")
        card = pg.locator('[data-testid="hub-site-reports-card"]')
        await card.wait_for()
        await shot(pg, "cx_reports_card_1440")
        await card.click()
        await pg.wait_for_selector('[data-testid="site-reports-frame"]')
        ok("JRN-608 Reports card opens Site Reports", "/site-reports" in pg.url)

        # JRN-616: Settings → Check connection
        await pg.goto(f"{frame_web}/settings", wait_until="networkidle")
        await pg.click('[data-testid="site-reports-check"]')
        await pg.wait_for_function(
            "() => document.querySelector('[data-testid=\"site-reports-status\"]')?.innerText === 'Connected'"
        )
        on = await pg.locator('[data-testid="site-reports-on-count"]').inner_text()
        addr = await pg.locator('[data-testid="site-reports-origin"]').inner_text()
        await pg.locator('[data-testid="site-reports-settings"]').scroll_into_view_if_needed()
        await shot(pg, "cx_settings_connected_1440")
        ok(
            "JRN-616 Settings: Connected, address (no key), N reports On",
            on.endswith("reports On for KKT") and addr == S,
            [on, addr],
        )

        # JRN-617 / 618 role screen (Accountant): ledger dropped at SitePe → "Removed at SitePe"
        stand(drop=["ledger"])
        await pg.click('[data-testid="site-reports-check"]')
        await pg.wait_for_timeout(800)
        await pg.goto(f"{frame_web}/roles", wait_until="networkidle")
        await pg.get_by_text("Accountant", exact=True).first.click()
        await pg.click('[data-testid="role-tab-site-reports"]')
        await pg.locator('[data-testid="site-reports-section"]').wait_for()
        removed = await pg.locator('[data-testid="site-reports-removed-ledger"]').count()
        await shot(pg, "cx_role_section_1440")
        ok("JRN-617 role screen marks Ledger 'Removed at SitePe'", removed == 1)
        stand(drop=[])
        requests.post(S + "/lab/set", json={"drop": []}, timeout=10)
        await ctx.close()

        # JRN-621 · Q-227: 360 px, frame mode
        ctx, pg = await session(br, frame_web, OWNER, 360, 740)
        await pg.goto(f"{frame_web}/site-reports", wait_until="networkidle")
        await (
            pg.frame_locator('[data-testid="site-reports-frame"]')
            .locator('[data-testid="cp-sites"]')
            .wait_for(timeout=20000)
        )
        lay = await pg.evaluate(LAYOUT)
        await shot(pg, "cx_frame_360")
        ok(
            "JRN-621 360 px: bar visible, frame fills the rest, one scroll bar (SitePe's)",
            lay["frame_fits"] and lay["bar_visible"] and not lay["page_scroll"],
            lay,
        )
        await ctx.close()
        ctx, pg = await session(br, frame_web, OWNER)
        await pg.goto(f"{frame_web}/site-reports", wait_until="networkidle")
        await (
            pg.frame_locator('[data-testid="site-reports-frame"]')
            .locator('[data-testid="cp-sites"]')
            .wait_for(timeout=20000)
        )
        lay = await pg.evaluate(LAYOUT)
        ok(
            "JRN-621 1440 px: bar visible, frame fills the rest, one scroll bar (SitePe's)",
            lay["frame_fits"] and lay["bar_visible"] and not lay["page_scroll"],
            lay,
        )
        await ctx.close()

        # JRN-606: any other address (like the preview) → a new tab, no frame, no error
        ctx, pg = await session(br, tab_web, OWNER)
        n = len(opens())
        async with ctx.expect_page() as newp:
            await pg.click('[data-testid="nav-site-reports"]')
        tab = await newp.value
        await tab.wait_for_url(lambda u: "/api/client-portal/app" in u, timeout=20000)
        await tab.locator('[data-testid="cp-sites"]').wait_for(timeout=20000)
        await shot(tab, "cx_newtab_sitepe_1440")
        errs = await pg.locator('[data-sonner-toast][data-type="error"]').count()
        ok(
            "JRN-606 other address: SitePe opens in a new tab, BillPe stays, no error",
            len(opens()) == n + 1 and "/site-reports" not in pg.url and errs == 0,
            pg.url,
        )
        await tab.close()
        await pg.goto(f"{tab_web}/reports", wait_until="networkidle")
        async with ctx.expect_page() as newp:
            await pg.click('[data-testid="hub-site-reports-card"]')
        tab = await newp.value
        await tab.wait_for_url(lambda u: "/api/client-portal/app" in u, timeout=20000)
        ok("JRN-608 card on another address: new tab", len(opens()) == n + 2)
        await tab.close()
        await ctx.close()

        # JRN-614: no key → the copy, Settings "Not connected"
        ctx, pg = await session(br, nokey_web, OWNER)
        n = len(opens())
        await pg.click('[data-testid="nav-site-reports"]')
        toast = pg.locator("[data-sonner-toast]")
        await toast.first.wait_for(timeout=15000)
        t = await toast.first.inner_text()
        await shot(pg, "cx_nokey_toast_1440")
        await pg.goto(f"{nokey_web}/settings", wait_until="networkidle")
        st = await pg.locator('[data-testid="site-reports-status"]').inner_text()
        ok("JRN-614 browser: no key copy shown, Settings Not connected, SitePe not called",
           "Site Reports is not connected yet. Ask the Owner to connect SitePe." in t and st == "Not connected" and len(opens()) == n, [t, st])  # fmt: skip
        await ctx.close()

        # JRN-611/612 people without access: no menu item, no card
        ctx, pg = await session(br, frame_web, "employee@kkt.in")
        await pg.goto(f"{frame_web}/reports", wait_until="networkidle")
        hidden = (
            await pg.locator('[data-testid="nav-site-reports"]').count()
            + await pg.locator('[data-testid="hub-site-reports-card"]').count()
        )
        ok("JRN-611/612 no access: no menu item, no card", hidden == 0)
        await ctx.close()
        ctx, pg = await session(br, frame_web, "support@kkt.in")
        try:
            await pg.locator('[data-testid="nav-site-reports"]').wait_for(timeout=15000)
            seen = 1
        except Exception:
            seen = 0
        await shot(pg, "cx_accountant_menu_1440")
        ok("JRN-609 Accountant (single reports) sees the menu item", seen == 1)
        await ctx.close()

        # JRN-619: another company sees nothing anywhere
        ctx, pg = await session(br, frame_web, None, staff=("TS7101", "9876571001", "582913"))
        found = 0
        for path in ("/dashboard", "/reports", "/settings", "/roles"):
            await pg.goto(f"{frame_web}{path}", wait_until="networkidle")
            found += await pg.locator(
                '[data-testid="nav-site-reports"], [data-testid="hub-site-reports-card"], '
                '[data-testid="site-reports-settings"], [data-testid="role-tab-site-reports"]'
            ).count()
        if await pg.locator("text=Super Admin").count():
            await pg.locator("text=Super Admin").first.click()
            found += await pg.locator('[data-testid="role-tab-site-reports"]').count()
        await shot(pg, "cx_other_company_roles_1440")
        ok("JRN-619 another company: no menu item, card, role section or Settings card", found == 0, found)
        await ctx.close()
        await br.close()

    blob = "".join(bodies)
    rep["q219_browser"] = {"responses": len(bodies), "key": blob.count(key), "spk_": blob.count("spk_")}
    ok(
        "Q-219 captured browser answers: key 0, spk_ 0",
        rep["q219_browser"]["key"] == 0 and rep["q219_browser"]["spk_"] == 0,
        rep["q219_browser"],
    )
    rep["PASS"] = all(c["pass"] for c in rep["checks"].values())
    json.dump(rep, open(x.out, "w"), indent=1, default=str)
    print("PASS" if rep["PASS"] else "FAIL")
    return 0 if rep["PASS"] else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
