"""Phase OA-DR (REQ-1396…1400): the owner app's drill. Every figure the website's report screen drills carries an
opaque token (signed, bound to link + company + report + filters + day + the report's build, ≤ MAX_AGE old); the drill
route answers the website's own drill rows (routers.powerful.drill_section) for it, in pages. No figure logic here."""

import base64
import hashlib
import hmac
import time

import orjson

from core.errors import ApiError
from services import owner_app_reports as OR

# The website screens' drill targets (frontend/src/pages/powerful/*.jsx onDrill), per figure of the answer:
# figs = head figure path → (by, id); rows = list path → (by, the row key that holds the id) or (by, None, fixed id)
_ALL = ("all", None)
DRILLS: dict = {
    "FIN-1": {"figs": {**{f"totals.{k}": _ALL for k in ("deal", "billed", "received", "due", "notbilled", "advance")},
                       "totals.refunds_owed": ("flow", "refund")},
              "rows": {"towers": ("tower", "tower_id"), "projects": ("project", "project_id")}},
    "FIN-2": {"figs": {"totals.collected": ("flow", "collected"), "totals.prev": ("flow", "prev"),
                       "totals.receipts": ("flow", "collected"), "totals.avg": ("flow", "collected"),
                       "totals.in_hand": ("kind", "In hand"), "totals.loan": ("mode", "LOAN_DISBURSEMENT")},
              "rows": {"days": ("day", "day"), "receipts": ("day", "day"), "banks": ("bank", "bank"),
                       "modes": ("mode", "mode_code")}},
    "FIN-3": {"figs": {**{f"totals.{k}": _ALL for k in ("due", "overdue", "advance")}, "totals.d90": ("band", "90+"),
                       "totals.not_due": ("band", "Not due"), "totals.other_bills": ("band", "Other bills")},
              "rows": {"bands": ("band", "band"), "top": ("booking", "booking_id"),
                       "debtors": ("booking", "booking_id")}},
    "INV-1": {"figs": {f"totals.{k}": ("cube", k) for k in ("total", "available", "hold", "booked", "sold", "blocked",
                                                              "not_for_sale", "landowner")},
              "rows": {"towers": ("tower", "tower_id")}},
    "PRJ-1": {"figs": {"totals.agreement_pending": ("cube", "agreement")}, "rows": {"facts": ("cube", "id")}},
    "CUS-1": {"figs": {**{f"totals.{k}": _ALL for k in ("customers", "active", "due", "advance_holders")},
                       "totals.family": ("type", "Family")},
              "rows": {"customers": ("customer", "customer_id")}},
    "SAL-1": {"figs": {"totals.bookings": ("cube", "bookings"), "totals.booked": ("cube", "bookings"),
                       "totals.avg_ticket": ("cube", "bookings"), "totals.signed_pct": ("cube", "pending"),
                       "totals.pending": ("cube", "pending"), "totals.cancelled": ("cube", "cancelled")},
              "rows": {}},
}  # fmt: skip


def refused() -> ApiError:
    return ApiError(422, "This figure's drill is not valid any more — open the report again", "BAD_DRILL")


def _b32(b: bytes) -> str:  # A–Z 2–7 only: a token can never read as a word (the P5 word scans use \b)
    return base64.b32encode(b).decode().rstrip("=")


def _unb32(s: str) -> bytes:
    return base64.b32decode(s + "=" * (-len(s) % 8))


def _mac(secret: str, bind: tuple, body: bytes) -> bytes:
    msg = "|".join(str(x) for x in bind).encode() + b"|" + body
    return hmac.new(secret.encode(), msg, hashlib.sha256).digest()[:16]


class Signer:
    """One report page's token maker: link + company + report + filters + day + build time are bound in every token."""

    def __init__(self, secret: str, link_id: str, company_id: str, code: str, fd: dict, day: str, built: float):
        self.secret, self.bind, self.fd, self.day, self.t = secret, (link_id, company_id, code), fd, day, int(built)

    def __call__(self, by: str, did) -> str:
        body = orjson.dumps([1, self.t, self.day, by, did, self.fd], option=orjson.OPT_SORT_KEYS)
        return _b32(body) + "." + _b32(_mac(self.secret, self.bind, body))


def read(secret: str, tok: str, link_id: str, company_id: str, code: str, today: str) -> tuple[dict, str, str | None]:
    """The token's (filters, by, id) — only for this link, company and report, today, within the report's cache age."""
    try:
        b, m = (tok or "").split(".")
        body, mac = _unb32(b), _unb32(m)
        ok = hmac.compare_digest(mac, _mac(secret, (link_id, company_id, code), body))
        v, t, day, by, did, fd = orjson.loads(body) if ok else (0,) * 6
    except Exception:
        raise refused() from None
    if not ok or v != 1 or day != today or not 0 <= time.time() - t <= OR.MAX_AGE + 1:
        raise refused()
    return fd, by, did


def _get(d, path: str):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def _put(d: dict, path: str, v) -> dict:
    """`d` with `path` set to v (copies only the dicts on the way down; the cached answer is never changed)."""
    k, _, rest = path.partition(".")
    return {**d, k: _put(d.get(k) or {}, rest, v) if rest else v}


def tag(code: str, data: dict, sign: Signer) -> dict:
    """REQ-1396: this page with a token on every drillable figure — `drill` {figure path: token} for the head figures,
    and a `drill` key on every drillable row of this page."""
    spec = DRILLS.get(code)
    if not spec:
        return data
    figs = {p: sign(by, did) for p, (by, did) in spec["figs"].items() if _get(data, p) is not None}
    for path, (by, key) in spec["rows"].items():
        rows = _get(data, path)
        if isinstance(rows, list) and rows:
            data = _put(data, path, [r | {"drill": sign(by, r[key])} if isinstance(r, dict) and r.get(key) not in (None, "") else r
                                     for r in rows])  # fmt: skip
    return data | {"drill": figs}


def row_extra(code: str, sign: Signer) -> dict:
    """Bytes a row's token adds, per list path (an id of up to 64 characters), counted by the page window."""
    n = len(sign("booking", "x" * 64)) + len(', "drill": ""')
    return {p: n for p in (DRILLS.get(code) or {}).get("rows", {})}


async def with_booking_ids(out: dict, company_id: str) -> dict:
    """BKA3d: a drill row that names a booking (booking_number) but has no booking_id gets one, last, so the app opens
    /sales/bookings/{id}. Nothing else in the rows (keys, order, values) changes; rows with a booking_id are as they were."""
    from db import db

    nos = {r["booking_number"] for r in out["rows"] if "booking_id" not in r and r.get("booking_number")}
    if not nos:
        return out
    q = {"company_id": company_id, "booking_number": {"$in": list(nos)}}
    ids = {b["booking_number"]: b["id"] async for b in db.bookings.find(q, {"_id": 0, "id": 1, "booking_number": 1})}
    rows = [r | {"booking_id": ids[r["booking_number"]]} if "booking_id" not in r and r.get("booking_number") in ids
            else r for r in out["rows"]]  # fmt: skip
    return {**out, "rows": rows}


def prepare(out: dict) -> dict:
    """The website drill answer split for paging: rows (as sent), their sizes and the columns in first-seen order."""
    rows, cols = out["rows"], {}
    for r in rows:
        cols.update(dict.fromkeys(r))
    return {"rows": rows, "sizes": [len(orjson.dumps(r)) + 1 for r in rows], "columns": list(cols), "t": time.time()}


def page(p: dict, offset: int, size: int) -> dict:
    """REQ-1400: ≤ size rows and ≤ PAGE_BYTES (at least one row); the OA2 cursor rules (level "drill")."""
    used, end, n = 0, offset, len(p["rows"])
    while end < n and end - offset < size:
        if end > offset and used + p["sizes"][end] > OR.PAGE_BYTES:
            break
        used, end = used + p["sizes"][end], end + 1
    return {"rows": p["rows"][offset:end], "columns": p["columns"], "total": n,
            "next_cursor": OR.cursor("drill", end) if end < n else None}  # fmt: skip
