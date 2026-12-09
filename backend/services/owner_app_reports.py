"""Phase OA2 (REQ-1154…1170): the हिंदू app's reports. Every answer is the website's own Powerful engine run as the
linked person (routers.powerful _run + _public: may_open, the P5 rule, project scope, the company guard), called from
routers/owner_app.py. This module only reshapes it into the contract (levels, cursor pages ≤ 100 KB, matches_website)
and never adds, rounds or recomputes a figure."""

import base64
import hashlib
import json
import re
import time
from datetime import UTC, datetime

import orjson

from core.errors import ApiError

LIVE = {"FIN-1": "fin", "FIN-2": "fin", "FIN-3": "fin", "INV-1": "inv", "PRJ-1": "prj", "SAL-1": "sal"}  # OA2 + OA3a
LEVELS = {  # level → the engine list(s) it pages through; every other key is the head, sent on every page
    "FIN-1": {"company": (), "project": ("projects",), "tower": ("towers",), "flat": ("top_due",),
              "customer": ("top_due",)},
    "FIN-2": {"company": ("days", "series"), "project": (), "tower": (), "flat": ("receipts", "in_hand", "bounced"),
              "customer": ("receipts", "in_hand", "bounced")},
    "FIN-3": {"company": (), "project": (), "tower": (), "flat": ("debtors",), "customer": ("customers",)},
    "INV-1": {"company": (), "project": ("board.projects",), "tower": ("towers",), "flat": ("rows",)},
    "PRJ-1": {"company": (), "project": (), "tower": ("towers",)},
    "SAL-1": {"company": ("monthly",), "project": (), "tower": (), "flat": ("register", "pending"),
              "customer": ("register", "pending")},
}  # fmt: skip
MAX_AGE, PAGE_BYTES, MAX_SIZE, MIN_APP_VERSION = 180, 60_000, 100, "1.0.0"
OPTION_KINDS = ("projects", "towers", "flat_types", "floor_bands", "facing", "customer_type", "sales", "statuses",
                "modes", "banks", "clearing", "received_by")  # fmt: skip
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PAGING = {"level", "cursor", "size"}


def bad(msg: str):
    return ApiError(422, msg, "BAD_FILTER")


_REG: dict = {}


def registry() -> dict:
    """Name, section, filters, dates and levels of each live report: the same registry the contract is built from."""
    if not _REG:
        from tools.owner_app_docs import registry as reg
        from tools.owner_app_spec import SPEC

        for r in reg():
            if r["id"] in LIVE:
                _REG[r["id"]] = {"id": r["id"].lower(), "code": r["id"], "name": r["name"], "section": r["section"],
                                 "meaning": r["meaning"], "filters": r["filters"], "dates": r["dates"],
                                 "levels": SPEC[r["id"]]["levels"]}  # fmt: skip
    return _REG


def code_of(rid: str) -> str:
    code = (rid or "").upper()
    if code not in LIVE:
        raise ApiError(404, "This report is not available", "REPORT_NOT_FOUND")
    return code


def rules(wu: dict) -> str:
    """Everything that can change what this person sees: their rights (P5 rule included) and project scope."""
    return hashlib.sha1(
        json.dumps([sorted(wu["permissions"]), sorted(wu.get("project_scope") or [])]).encode()
    ).hexdigest()


def parse(code: str, items: list[tuple[str, str]], opts: dict) -> tuple[dict, str, int, int]:
    """Query → (website filters, level, page offset, page size). Anything unknown answers 422 BAD_FILTER."""
    reg = registry()[code]
    allowed = set(reg["filters"]) | set(reg["dates"]) | PAGING
    fd: dict = {}
    for k, v in items:
        if k not in allowed:
            raise bad(f"Unknown filter: {k}")
        if k in reg["filters"]:
            if v not in {o["id"] for o in opts.get(k) or []}:
                raise bad(f"{k}: this value does not exist in the company")
            if v not in fd.setdefault(k, []):
                fd[k].append(v)
            continue
        if k in fd:
            raise bad(f"{k} given twice")
        if k not in PAGING and not DAY.match(v):
            raise bad(f"{k} must be a date (YYYY-MM-DD)")
        fd[k] = v
    level = fd.pop("level", "company")
    if level not in reg["levels"]:
        raise bad(f"level must be one of {', '.join(reg['levels'])}")
    offset = cursor_offset(fd.pop("cursor", None), level)
    size = fd.pop("size", str(MAX_SIZE))
    if not size.isdigit() or not 1 <= int(size) <= MAX_SIZE:
        raise bad(f"size must be 1–{MAX_SIZE}")
    return fd, level, offset, int(size)


def cursor(level: str, offset: int) -> str:
    return base64.urlsafe_b64encode(f"v1:{level}:{offset}".encode()).decode().rstrip("=")


def cursor_offset(cur: str | None, level: str) -> int:
    if not cur:
        return 0
    try:
        v, lv, off = base64.urlsafe_b64decode(cur + "=" * (-len(cur) % 4)).decode().split(":")
        assert v == "v1" and lv == level and off.isdigit()
        return int(off)
    except Exception:
        raise bad("This page cursor is not valid for these filters — start again") from None


def _get(d: dict, path: str):
    a, _, b = path.partition(".")
    return (d.get(a) or {}).get(b) if b else d.get(a)


def _head(code: str, out: dict) -> dict:
    paths = {p for lv in LEVELS[code].values() for p in lv}
    head = {k: v for k, v in out.items() if k not in paths}
    for p in paths:
        a, _, b = p.partition(".")
        if b and isinstance(out.get(a), dict):
            head[a] = {k: v for k, v in out[a].items() if k != b}
    return head


def shape(code: str, out: dict) -> dict:
    """The website's public answer split into the head and the per-level lists (sizes kept for paging). No maths."""
    paths = {p for lv in LEVELS[code].values() for p in lv}
    lists, head = {p: _get(out, p) or [] for p in paths}, _head(code, out)
    return {"head": head, "lists": lists, "sizes": {p: [len(orjson.dumps(x)) for x in v] for p, v in lists.items()},
            "head_bytes": len(orjson.dumps(head)), "as_of": out.get("to_date") or out.get("as_of"),
            "generated_at": datetime.now(UTC).isoformat(), "t": time.time(),
            "checks": [{"name": t["check"], "ok": bool(t["ok"])} for t in out.get("ties") or []],
            "ok": bool(out.get("ties_ok"))}  # fmt: skip


def opt(kind: str, v) -> dict:
    if isinstance(v, str):
        return {"id": v, "name": v}
    keep = {"projects": ("id", "code", "name"), "towers": ("id", "name", "project_id")}.get(kind, ("id", "name"))
    return {k: v.get(k) for k in keep}


def _window(code: str, p: dict, level: str, offset: int, size: int) -> tuple[list, int]:
    """This page's rows: ≤ size rows and ≤ PAGE_BYTES with the head (at least one row)."""
    flat = p.setdefault("flat", {}).get(level)
    if flat is None:
        flat = p["flat"][level] = [(n, i) for n in LEVELS[code][level] for i in range(len(p["lists"][n]))]
    room, used, end = PAGE_BYTES - p["head_bytes"] - 1500, 0, offset
    while end < len(flat) and end - offset < size:
        n, i = flat[end]
        s = p["sizes"][n][i] + 1
        if end > offset and used + s > room:
            break
        used, end = used + s, end + 1
    return flat, end


def _data(code: str, p: dict, level: str, flat: list, offset: int, end: int) -> dict:
    data = dict(p["head"])
    for n in LEVELS[code][level]:
        rows = [p["lists"][n][i] for m, i in flat[offset:end] if m == n]
        a, _, b = n.partition(".")
        data[a] = {**data.get(a, {}), b: rows} if b else rows
    return data


def _envelope(code: str, p: dict, fd: dict, level: str, offset: int, end: int, total: int) -> dict:
    reg = registry()[code]
    return {"id": reg["id"], "code": code, "name": reg["name"], "as_of": p["as_of"], "generated_at": p["generated_at"],
            "filters_applied": fd, "level": level, "matches_website": {"ok": p["ok"], "checks": p["checks"]},
            "page": {"size": end - offset, "next": cursor(level, end) if end < total else None, "total": total},
            "cache": {"age_s": max(0, int(time.time() - p["t"])), "max_age_s": MAX_AGE}}  # fmt: skip


def page(code: str, p: dict, fd: dict, level: str, offset: int, size: int) -> dict:
    """One page as a dict: the envelope, the head and the next rows of this level's lists."""
    flat, end = _window(code, p, level, offset, size)
    return _envelope(code, p, fd, level, offset, end, len(flat)) | {"data": _data(code, p, level, flat, offset, end)}


def summary(fd: dict) -> str:
    """The filters in a few words for Global History ("all data" when nothing is picked)."""
    parts = [f"{k} {v}" if isinstance(v, str) else f"{k} ×{len(v)}" for k, v in sorted(fd.items())]
    return ", ".join(parts) or "all data"
