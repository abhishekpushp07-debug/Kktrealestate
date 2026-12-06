"""5S guard: every money tile on the reports hub ties to the report it opens (same default period, same viewer).
Catches the 4 ₹0 hub tiles a pure-ASGI middleware swap produced. Usage: hub_tieout.py BASE [AS_OF]"""

import os
import sys

import httpx


def numbers(d: dict) -> set:
    return {v for v in (d or {}).values() if isinstance(v, int | float) and not isinstance(v, bool)}


def check(c: httpx.Client, warm: bool = True) -> list[str]:
    if warm:  # the everyday screens first, as a person opens them (the ₹0 tiles needed this history to show)
        from tools.golden import SCREENS

        for p in SCREENS:
            c.get(p)
    hub = c.get("/api/reports/v3").raise_for_status().json()
    bad = []
    for seg in hub["segments"]:
        for t in seg["tiles"]:
            if not t or t.get("headline_paise") is None:
                continue
            r = c.get(f"/api/reports/v3/{t['key']}", params={"page_size": 1}).raise_for_status().json()
            tot = r.get("totals") or {}
            ok = numbers(tot) | {(tot.get("account_dues") or 0) + (tot.get("cash_dues") or 0)}  # customer-status: dues
            if t["headline_paise"] not in ok:
                bad.append(
                    f"{t['key']}: hub tile {t['headline_paise']} not in report totals {sorted(numbers(r.get('totals')))[:6]}"
                )
    return bad


def client(base: str, as_of: str | None = None) -> httpx.Client:
    h = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")}
    if as_of:
        h["x-as-of"] = as_of
    c = httpx.Client(base_url=base, timeout=300, headers=h)
    pw = os.environ["DEMO_PASSWORD"]
    tok = c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": pw}).json()["access_token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    bad = check(client(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
    print("\n".join(bad) or "HUB TILES TIE: every money tile equals its report's total")
    sys.exit(1 if bad else 0)
