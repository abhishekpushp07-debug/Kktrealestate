"""Phase CX: the "Site Reports" button (SitePe's read-only construction reports, KKT only).
BillPe keeps only the role-wise setup, the last connection check (status, time, catalog ids / names / groups / On flags)
and history rows. The key and every one-time link stay out of the database, logs, history and error text."""

import asyncio
import logging
import os
from datetime import UTC, datetime
from urllib.parse import urlsplit

import httpx

from core.errors import ApiError
from core.timing import span
from db import db

log = logging.getLogger("kkt.site_reports")
for _name in ("httpx", "httpcore"):  # their INFO / DEBUG lines carry the address and the headers
    logging.getLogger(_name).setLevel(logging.WARNING)

DEFAULT_BASE = "https://sitepe.app"
OPEN_PATH = "/api/client-portal/v1/open-link"
CATALOG_PATH = "/api/client-portal/v1/reports-catalog"
TIMEOUT = 15
STATUS_KEY = "site_reports_sitepe"
BOOK_ID = "universal-book"
BUILT_IN = [  # SitePe's 15 ids (2026-12-04), offered until the first catalog check
    ("current-status", "Current Status", "Site reports"),
    ("total-party-dues", "Total Party Dues", "Site reports"),
    ("company-insights.suppliers", "Company Insights · Suppliers", "Company insights"),
    ("company-insights.parties", "Company Insights · Parties", "Company insights"),
    ("company-insights.site-suppliers", "Company Insights · Site suppliers", "Company insights"),
    ("company-insights.site-parties", "Company Insights · Site parties", "Company insights"),
    ("dues-advance-book", "Dues & Advance Book", "Site reports"),
    ("site-cost", "Site Cost", "Site reports"),
    ("cash-day-book", "P5 Day Book (SitePe)", "Site reports"),
    ("ledger", "Ledger", "Site reports"),
    ("subcontract.report", "Subcontract Report", "Subcontract"),
    ("subcontract.cards", "Subcontract Cards", "Subcontract"),
    ("real-stock-status", "Real Stock Status", "Stock & programme"),
    ("work-programme", "Work Programme", "Stock & programme"),
    (BOOK_ID, "Universal Book (monthly PDF)", "Monthly files"),
]
MODES = ("none", "all", "some")
SHOWN_AS = {"cash-day-book": "P5 Day Book (SitePe)"}  # REQ-441 kept (owner decision): BillPe's screens never say "cash"
STATUS_LABELS = {
    "not_connected": "Not connected",
    "connected": "Connected",
    "key_refused": "Key refused",
    "portal_closed": "Portal closed at SitePe",
    "not_answering": "SitePe not answering",
}
COPY = {  # REQ-1105…1112: the exact English shown on BillPe
    "no_key": "Site Reports is not connected yet. Ask the Owner to connect SitePe.",
    "key_refused": "SitePe did not accept BillPe's key. Ask the Owner for a new key.",
    "portal_closed": "SitePe has closed Site Reports for now.",
    "no_site": "SitePe has no site for KKT yet.",
    "no_report": "None of your Site Reports is turned on at SitePe yet. Ask the Owner.",
    "setup": "Site Reports setup needs a fix. Ask the Owner.",
    "busy": "Too many opens this minute. Please try again in a minute.",
    "down": "SitePe is not answering. Please try again later.",
}
CODES = {
    "no_key": "SITE_REPORTS_NOT_CONNECTED",
    "key_refused": "SITE_REPORTS_KEY_REFUSED",
    "portal_closed": "SITE_REPORTS_CLOSED",
    "no_site": "SITE_REPORTS_NO_SITE",
    "no_report": "SITE_REPORTS_NO_REPORT",
    "setup": "SITE_REPORTS_SETUP",
    "busy": "SITE_REPORTS_BUSY",
    "down": "SITE_REPORTS_DOWN",
}
REASONS = {  # the history line's "(reason)"
    "no_key": "not connected",
    "key_refused": "key refused",
    "portal_closed": "portal closed",
    "no_site": "no site",
    "no_report": "no report on",
    "setup": "setup needs a fix",
    "busy": "too many opens",
    "down": "SitePe not answering",
    "no_access": "no access",
}
FORBIDDEN_403 = {  # SitePe's exact details (door.py)
    "Portal abhi band hai.": "portal_closed",
    "Abhi aapki koi site nahi.": "no_site",
    "Is person ki koi report abhi On nahi.": "no_report",
}
_client: dict = {}


class Refused(Exception):
    def __init__(self, kind: str, result):
        super().__init__(kind)
        self.kind, self.result = kind, result


def key() -> str:
    return (os.environ.get("SITEPE_CLIENT_KEY") or "").strip()


def base() -> str:
    return ((os.environ.get("SITEPE_BASE_URL") or "").strip() or DEFAULT_BASE).rstrip("/")


def address() -> str:
    """The SitePe address as shown in Settings: scheme + host only."""
    p = urlsplit(base())
    return f"{p.scheme}://{p.netloc}"


def http() -> httpx.AsyncClient:
    c = _client.get("c")
    if c is None or c.is_closed:
        c = _client["c"] = httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=False, trust_env=False)
    return c


async def _call(method: str, path: str, body: dict | None = None) -> httpx.Response:
    """One SitePe call, 15 s at most in all. Exceptions never carry the address or the key out of here."""
    headers = {"X-SitePe-Key": key(), "Accept": "application/json"}
    try:
        with span("sitepe"):
            return await asyncio.wait_for(
                http().request(method, base() + path, headers=headers, json=body), TIMEOUT + 0.5
            )
    except (TimeoutError, httpx.HTTPError) as e:
        raise Refused(
            "down", "timeout" if isinstance(e, (TimeoutError, httpx.TimeoutException)) else "no answer"
        ) from None


def _detail(r: httpx.Response) -> str:
    try:
        d = r.json().get("detail")
    except Exception:
        return ""
    return d.strip() if isinstance(d, str) else ""


def kind_of(r: httpx.Response) -> str:
    """A SitePe refusal → our copy key (REQ-1106…1112)."""
    s = r.status_code
    if s == 401:
        return "key_refused"
    if s == 403:
        d = _detail(r)
        return FORBIDDEN_403.get(d) or next(
            (k for t, k in FORBIDDEN_403.items() if t.rstrip(".") in d), "portal_closed"
        )
    if s == 400:
        return "setup"
    if s == 429:
        return "busy"
    return "down"


def _own_link(url) -> str | None:
    """Only a link on the SitePe address itself is ever handed to the browser."""
    if not isinstance(url, str):
        return None
    p, b = urlsplit(url), urlsplit(base())
    return url if p.scheme in ("https", b.scheme) and p.netloc == b.netloc else None


async def open_link(staff_name: str, role: str, reports: list[str] | None) -> str:
    if not key():
        raise Refused("no_key", "no key")
    body = {"staff_name": (staff_name or "").strip()[:80], "role": (role or "").strip()[:60]}
    if reports is not None:
        body["reports"] = reports
    r = await _call("POST", OPEN_PATH, body)
    if r.status_code != 200:
        raise Refused(kind_of(r), r.status_code)
    try:
        url = _own_link(r.json().get("url"))
    except Exception:
        url = None
    if not url:
        raise Refused("down", "bad answer")
    return url


# ── the last connection check (metadata only) ──


def built_in() -> list[dict]:
    return [{"id": i, "name": n, "group": g, "on": None} for i, n, g in BUILT_IN]


async def stored() -> dict:
    return await db.settings.find_one({"key": STATUS_KEY}, {"_id": 0}) or {}


async def catalog() -> tuple[list[dict], str]:
    """The latest catalog (ids, names, groups, On flags), or the built-in 15 before the first good check."""
    s = await stored()
    return (s["catalog"], "catalog") if s.get("catalog") else (built_in(), "built_in")


def _clean_catalog(data) -> list[dict] | None:
    rows = (data or {}).get("reports") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return None
    out = []
    for r in rows:
        if isinstance(r, dict) and isinstance(r.get("id"), str) and r["id"]:
            out.append({"id": r["id"][:80], "name": SHOWN_AS.get(r["id"]) or str(r.get("name") or r["id"])[:120],
                        "group": str(r.get("group") or "")[:80], "on": bool(r.get("on"))})  # fmt: skip
    return out


async def check() -> dict:
    """Settings → Check connection, the daily check and the one after boot: reports-catalog (no figures, no link used)."""
    now = datetime.now(UTC).isoformat()
    if not key():
        return {"status": "not_connected", "checked_at": now}
    status, rows, portal_on = "not_answering", None, None
    try:
        r = await _call("GET", CATALOG_PATH)
        if r.status_code == 200:
            data = r.json()
            rows = _clean_catalog(data)
            portal_on = bool(data.get("portal_on")) if isinstance(data, dict) else None
            status = (
                "connected"
                if rows is not None and portal_on
                else ("portal_closed" if rows is not None else "not_answering")
            )
        else:
            status = {"key_refused": "key_refused", "portal_closed": "portal_closed"}.get(kind_of(r), "not_answering")
    except Refused:
        status = "not_answering"
    except ValueError:
        status = "not_answering"
    upd = {"status": status, "checked_at": now}
    if rows is not None:  # REQ-1115: a failed check keeps the last good catalog
        upd |= {"catalog": rows, "portal_on": portal_on, "catalog_at": now}
    await db.settings.update_one({"key": STATUS_KEY}, {"$set": upd}, upsert=True)
    return upd


async def overview() -> dict:
    s = await stored()
    status = s.get("status") if key() and s.get("status") else "not_connected"
    rows = s.get("catalog") or []
    return {
        "status": status,
        "label": STATUS_LABELS[status],
        "address": address(),
        "checked_at": s.get("checked_at") if key() else None,
        "reports_on": sum(1 for r in rows if r.get("on")),
        "reports_listed": len(rows),
        "portal_on": s.get("portal_on"),
    }


# ── role-wise access ──


def setting_of(role: dict) -> dict:
    s = role.get("site_reports") or {}
    mode = s.get("mode") if s.get("mode") in MODES else "none"
    return {"mode": mode, "reports": sorted(set(s.get("reports") or [])) if mode == "some" else []}


def is_boss(user: dict) -> bool:
    from services.staff_auth import is_owner, is_super

    return is_owner(user) or is_super(user)


async def access_of(user: dict) -> dict:
    """{"mode": "all"} | {"mode": "some", "reports": [...ids in the latest catalog]} | {"mode": "none"}."""
    if is_boss(user):
        return {"mode": "all", "reports": None}
    from services.rbac import user_role_ids

    ids = user.get("role_ids") or user_role_ids(user)
    roles = (
        await db.roles.find({"id": {"$in": ids}, "is_active": True}, {"_id": 0, "site_reports": 1}).to_list(None)
        if ids
        else []
    )
    picked: set[str] = set()
    for r in roles:
        s = setting_of(r)
        if s["mode"] == "all":
            return {"mode": "all", "reports": None}
        picked |= set(s["reports"])
    rows, _src = await catalog()
    live = {r["id"] for r in rows}
    sent = sorted(picked & live)  # REQ-1116: an id SitePe no longer lists is never sent
    return {"mode": "some", "reports": sent} if sent else {"mode": "none", "reports": []}


def role_label(user: dict) -> str:
    from services.staff_auth import is_owner

    if is_owner(user):
        return "Owner"
    return user.get("role_name") or (user.get("role_names") or ["Staff"])[0] or "Staff"


# ── the daily check (and one after boot), leader only ──


async def check_loop():
    from core import company_scope as cs
    from services.company_home import home_company_id

    await asyncio.sleep(120)  # after boot, lightly: never in the way of serving
    while True:
        try:
            cid = await home_company_id()
            if cid and key():
                with cs.use_company(cid, "site reports check"):
                    before = (await stored()).get("status")
                    after = await check()
                    if after["status"] != before:
                        from utils import write_audit

                        await write_audit(None, "site_reports.check", "site_reports", "sitepe",
                                          before={"status": before}, after={"title": "SitePe connection checked",
                                                                            "status": STATUS_LABELS[after["status"]], "by": "daily check"},
                                          company_id=cid)  # fmt: skip
        except Exception as e:
            log.warning("site reports check skipped (%s)", type(e).__name__)
        await asyncio.sleep(24 * 3600)
