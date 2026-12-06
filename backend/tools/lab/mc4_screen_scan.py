"""MC4 screen wording scan (REQ-1061, Q-208): sign in as a Standard English company in a real browser and read every
screen route (ids from that company's own rows) plus the receipt / statement / allotment / cost-sheet print pages.
Counts forbidden words (any case) in document.title, the visible text (page titles, empty states), every toast shown,
and placeholder / title / aria-label / aria-placeholder / aria-description / alt.

python tools/lab/mc4_screen_scan.py --web http://127.0.0.1:8098 --db kkt_wt_src --who TS7303:9876573003:582913 --out /tmp/s.json"""

import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path

from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

FORBIDDEN = re.compile(r"\bP5\b|\bRoznamcha\b|\bCounter\b|\bKKT\b|[\u0900-\u097F]+", re.I)  # MC4-r1: any case
ROUTES = [
    "/", "/dashboard", "/projects", "/projects/{project}", "/flats", "/customers", "/customers/new",
    "/customers/{customer}", "/customers/{customer}/edit", "/leads", "/leads?tab=visits", "/bookings", "/bookings/new",
    "/bookings/{booking}", "/bookings/{booking}?tab=ledger", "/bookings/{booking}?tab=schedule",
    "/bookings/{booking}?tab=documents", "/bookings/{booking}?tab=history", "/payments", "/payments?tab=demands",
    "/payments?tab=cheques", "/documents", "/family", "/project-loans", "/demands", "/agreement-desk", "/messaging",
    "/roznamcha", "/reports", "/reports/exports", "/reports/powerful", "/inventory/building", "/service-requests",
    "/users", "/roles", "/admin/access-control", "/admin/audit-logs", "/audit", "/history", "/settings",
    "/settings/definitions", "/settings/catalogues", "/masters", "/website/settings", "/website/notices",
    "/print/receipt/{payment}", "/print/statement/{booking}", "/print/allotment/{booking}",
    "/print/cost-sheet/{booking}",
]  # fmt: skip
ATTRS = ["placeholder", "title", "aria-label", "aria-placeholder", "aria-description", "alt"]
ATTR_JS = f"""() => [...document.querySelectorAll('{",".join(f"[{a}]" for a in ATTRS)}')]
  .flatMap(e => {json.dumps(ATTRS)}.map(a => e.getAttribute(a)).filter(Boolean)).join('\\n')"""
# MC4-r1: every toast that appears during the session (sonner), read and cleared per screen
TOAST_INIT = """(() => { window.__toasts = []; const grab = () =>
  document.querySelectorAll('[data-sonner-toast]').forEach(t => { const s = t.innerText || '';
    if (s && !window.__toasts.includes(s)) window.__toasts.push(s); });
  new MutationObserver(() => setTimeout(grab, 150))  // read after the wording layer has run on the new node
  .observe(document, {subtree: true, childList: true, characterData: true}); })()"""
TEXT_JS = """() => ['document.title: ' + document.title, document.body.innerText,
  ...(window.__toasts || []).map(t => 'toast: ' + t)].join('\\n')"""


def ids(db, cid):
    one = lambda coll, q=None: (db[coll].find_one({"company_id": cid, **(q or {})}, {"_id": 0, "id": 1}) or {}).get(
        "id"
    )  # noqa: E731
    return {"project": one("projects"), "customer": one("customers"),
            "booking": one("bookings", {"cash_in_agreement": "included"}) or one("bookings"),
            "payment": one("payments", {"payment_mode_code": "CASH"})}  # fmt: skip


async def scan(web, who, smp, extra_routes):
    from playwright.async_api import async_playwright

    code, phone, pin = who.split(":")
    hits, seen, errors = [], 0, []
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={"width": 1440, "height": 900})
        await pg.add_init_script(TOAST_INIT)
        await pg.goto(f"{web}/login", wait_until="networkidle")
        if await pg.locator('[data-testid="staff-login-code"]').count() == 0:
            for t in ("login-tab-staff", "login-staff-tab", "staff-tab"):
                if await pg.locator(f'[data-testid="{t}"]').count():
                    await pg.click(f'[data-testid="{t}"]')
        await pg.fill('[data-testid="staff-login-code"]', code)
        await pg.fill('[data-testid="staff-login-phone"]', phone)
        await pg.fill('[data-testid="staff-login-pin"]', pin)
        await pg.click('[data-testid="staff-login-submit"]')
        await pg.wait_for_url(lambda u: "/login" not in u, timeout=30000)
        await pg.wait_for_load_state("networkidle")
        await pg.wait_for_timeout(1500)
        for r in ROUTES + extra_routes:
            try:
                url = r.format(**smp)
            except KeyError:
                continue
            try:
                await pg.goto(web + url, wait_until="networkidle", timeout=30000)
                await pg.wait_for_timeout(700)
                text = await pg.evaluate(TEXT_JS)
                text += "\n" + await pg.evaluate(ATTR_JS)
            except Exception as e:  # noqa: BLE001 — a page that will not load is a finding
                errors.append({"route": url, "error": str(e)[:160]})
                continue
            seen += 1
            for m in list(FORBIDDEN.finditer(text))[:6]:
                hits.append({"route": url, "word": m.group(0), "text": text[max(0, m.start() - 60) : m.end() + 60]})
        await br.close()
    return seen, hits, errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", required=True)
    ap.add_argument("--who", required=True)
    ap.add_argument("--db", default=os.environ.get("DB_NAME"))
    ap.add_argument("--route", action="append", default=[])
    ap.add_argument("--out", required=True)
    x = ap.parse_args()
    from tools._env import bind_db

    bind_db(x.db)
    db = MongoClient(os.environ["MONGO_URL"])[x.db]
    cid = db.companies.find_one({"company_code": x.who.split(":")[0]})["id"]
    seen, hits, errors = asyncio.run(scan(x.web.rstrip("/"), x.who, ids(db, cid), x.route))
    Path(x.out).write_text(
        json.dumps({"screens": seen, "forbidden": hits, "errors": errors}, indent=1, ensure_ascii=False)
    )
    print(f"screens {seen} · forbidden shown {len(hits)} · errors {len(errors)}")
    return 0 if not hits and not errors else 1


if __name__ == "__main__":
    sys.exit(main())
