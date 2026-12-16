"""A3-4 INV-1…5 Powerful Inventories. Read-only: every figure is summed from the rows of the classic report it merges
(reports_v3.inventory / bookings providers), in the viewer's own inventory layer, so each ties to that report."""

import re
from datetime import date, datetime

from db import db
from reports_powerful import base as B
from reports_v3 import bookings as BK
from reports_v3 import inventory as IV
from services import clock

STATUSES = ["Available", "Hold", "Booked", "Sold", "Blocked", "Not for sale"]
DAY_BANDS = [(30, "Under 30 days"), (90, "30–90 days"), (180, "90–180 days"), (365, "180–365 days"),
             (10**9, "Over a year")]  # fmt: skip
DEAL_KEYS = {"agreement_value", "realised_rate", "discount", "discount_pct", "booked_value", "rate_gap", "agreed_rate"}


async def _ctx(user: dict, key: str) -> dict:
    """The classic report's own provider context (same data stamp), so INV reads exactly its rows."""
    from reports_v3.registry import REGISTRY
    from routers.reports_v3 import _data_stamp

    return {"as_of": clock.today(), "stamp": await _data_stamp(REGISTRY[key], user["company_id"]), "params": {}}


def _bhk(code) -> str:
    return (code or "—").split("-")[0]


def _keep(f: dict):
    def ok(r: dict) -> bool:
        return (
            (not f.get("projects") or r.get("project_id") in f["projects"])
            and (not f.get("towers") or r.get("tower_id") in f["towers"])
            and (not f.get("flat_types") or _bhk(r.get("flat_type")) in f["flat_types"])
            and (not f.get("facing") or (r.get("facing") or "—") in f["facing"])
            and (not f.get("floor_bands") or B.floor_band(r.get("floor_no")) in f["floor_bands"])
        )

    return ok


async def _flats(user: dict, f: dict, key: str = "inventory-status") -> list[dict]:
    return [r for r in await IV.flats(user, await _ctx(user, key)) if _keep(f)(r)]


def _link(r: dict) -> str:
    if r.get("booking_id"):
        return f"/bookings/{r['booking_id']}"
    return f"/projects/{r['project_id']}?tab=inventory&view=building"


def _ties(pairs: list) -> tuple[list, bool]:
    ties = [{"check": c, "a": a, "b": b, "ok": a == b} for c, a, b in pairs]
    return ties, all(t["ok"] for t in ties)


def _shell(code: str, name: str, question: str, user: dict, defs: list, **kw) -> dict:
    ties, ok = _ties(kw.pop("pairs"))
    return {"code": code, "name": name, "question": question, "account_only": not B.sees_p5(user),
            "as_of": clock.today().isoformat(), "ties": ties, "ties_ok": ok,
            "definitions": [{"term": a, "text": b} for a, b in defs], **kw}  # fmt: skip


def _group(rows: list, key, fields=("n",)) -> list[dict]:
    out: dict = {}
    for r in rows:
        k = key(r)
        g = out.setdefault(k, {"key": k, "n": 0, "area": 0, "value": 0})
        g["n"] += 1
        g["area"] += r.get("area") or 0
        g["value"] += r.get("price") or 0
    return sorted(out.values(), key=lambda g: -g["value"] or -g["n"])


# ---------- INV-1 Flat Status Board (merges inventory-status, stacking-plan) ----------
async def inv1(user: dict, f: dict) -> dict:
    rows = await _flats(user, f)
    c = {s: sum(1 for r in rows if r["status"] == s) for s in STATUSES}
    land = sum(1 for r in rows if r["category"] == "LANDOWNER")
    totals = {"total": len(rows), **{s.lower().replace(" ", "_"): n for s, n in c.items()}, "landowner": land}
    towers: dict = {}
    for r in rows:
        t = towers.setdefault(r["tower_id"], {"tower_id": r["tower_id"], "tower": r["tower"], "project": r["project"],
                                              "project_id": r["project_id"], "total": 0, **{s: 0 for s in STATUSES}})  # fmt: skip
        t["total"] += 1
        t[r["status"]] = t.get(r["status"], 0) + 1
    for t in towers.values():
        t["pct"] = {s: round(100 * t[s] / t["total"], 1) for s in STATUSES}
    classic = IV.status_totals(None, rows)
    items = [r | {"k_cube": ["total", r["status"].lower().replace(" ", "_"),
                             *(["landowner"] if r["category"] == "LANDOWNER" else [])],
                  "_d": {"title": r["flat_code"], "sub": f"{r['status']} · {r['flat_type']}", "link": _link(r),
                         "figs": [["Area sq ft", r["area"], "", "n"]]}} for r in rows]  # fmt: skip
    return _shell("INV-1", "Flat Status Board", "What is sold, held and free, flat by flat?", user,
                  [("Status", "The flat's status in your inventory view (display layer for sales users)."),
                   ("Landowner", "Flats in the Landowner owner-share category, whatever their status.")],
                  totals=totals, donut=[{"status": s, "n": n} for s, n in c.items() if n],
                  towers=sorted(towers.values(), key=lambda t: (t["project"], t["tower"])),
                  board=IV.stack_illus(rows, None), rows=items, items=items,
                  insights=_ins1(totals),
                  pairs=[("Σ status counts = classic Inventory status", sum(c.values()), classic["flats"]),
                         *[(f"{s} = classic Inventory status", c[s], classic["by_status"].get(s, 0)) for s in STATUSES]])  # fmt: skip


def _ins1(t: dict) -> list[str]:
    if not t["total"]:
        return ["No flats match these filters."]
    sold = t["booked"] + t["sold"]
    return [f"{sold} of {t['total']} flats are booked or sold ({round(100 * sold / t['total'])}%).",
            f"{t['available']} flats are free to sell; {t['hold']} are on hold.",
            f"{t['blocked'] + t['not_for_sale']} flats are out of sale (Blocked or Not for sale); {t['landowner']} are landowner units."]  # fmt: skip


# ---------- INV-2 Unsold Stock & Price List (merges price-list) ----------
async def _since(ids: list[str]) -> dict:
    return {x["id"]: x.get("status_changed_at") or x.get("created_at")
            async for x in db.flats.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "status_changed_at": 1, "created_at": 1})}  # fmt: skip


def _days(iso, today: date):
    return (today - datetime.fromisoformat(iso).date()).days if iso else None


async def inv2(user: dict, f: dict) -> dict:
    ctx = await _ctx(user, "price-list")
    rows = [r for r in await IV.unsold(user, ctx) if _keep(f)(r)]
    since, today = await _since([r["flat_id"] for r in rows]), clock.today()
    for r in rows:
        r["days_unsold"] = _days(since.get(r["flat_id"]), today)
        d = r["days_unsold"]
        r["k_band"] = next(lbl for m, lbl in DAY_BANDS if d is None or d < m) if d is not None else "Unknown"
        r["k_cube"] = ["units", "area", "value", "rate", "days"]
        r["_d"] = {"title": r["flat_code"], "sub": f"{r['status']} · {r['flat_type']} · {r['area']} sq ft",
                   "link": _link(r), "figs": [["List price", r["price"], "", "m"], ["Days unsold", r["days_unsold"] or 0, "", "n"]]}  # fmt: skip
    area, value = sum(r["area"] for r in rows), sum(r["price"] for r in rows)
    ds = [r["days_unsold"] for r in rows if r["days_unsold"] is not None]
    totals = {"units": len(rows), "area": area, "value": value, "avg_rate": round(value / area) if area else 0,
              "avg_days": round(sum(ds) / len(ds)) if ds else 0}  # fmt: skip
    classic = IV.price_totals(None, rows)
    bars = {"project": _group(rows, lambda r: r["project"]), "tower": _group(rows, lambda r: r["tower"]),
            "type": _group(rows, lambda r: _bhk(r["flat_type"])), "floor": _group(rows, lambda r: B.floor_band(r["floor_no"])),
            "facing": _group(rows, lambda r: r["facing"])}  # fmt: skip
    bands = [{"band": lbl, "n": sum(1 for r in rows if r["k_band"] == lbl)} for _, lbl in DAY_BANDS]
    return _shell("INV-2", "Unsold Stock & Price List", "What is the unsold stock worth, and at what price?", user,
                  [("Unsold", "Available or on hold, in your inventory view."),
                   ("Value", "List price of each unsold flat (the classic price list)."),
                   ("Days unsold", "Days since the flat last became Available (status changed), else since it was created.")],
                  totals=totals, bars=bars, bands=bands, rows=rows, items=rows, insights=_ins2(totals, bars),
                  pairs=[("Units = classic Price list", len(rows), classic["flats"]),
                         ("Value = classic Price list", value, sum(classic["value_by_status"].values()))])  # fmt: skip


def _ins2(t: dict, bars: dict) -> list[str]:
    if not t["units"]:
        return ["Nothing unsold matches these filters."]
    top = bars["tower"][0]
    return [f"{t['units']} unsold flats over {t['area']:,.0f} sq ft.",
            f"{top['key']} holds the most unsold value ({top['n']} flats).",
            f"Unsold flats have waited {t['avg_days']} days on average."]  # fmt: skip


# ---------- INV-3 Flat-type Mix & Rate Realisation (merges realised-rate) ----------
async def inv3(user: dict, f: dict) -> dict:
    p5 = B.sees_p5(user)
    flats = await _flats(user, f, "price-list")
    bf = {k: f.get(k) for k in ("projects", "towers", "flat_types")}  # booking rows carry no floor / facing
    sold_rows = [r for r in await BK.realised(user, await _ctx(user, "realised-rate")) if _keep(bf)(r)]
    types: dict = {}
    for r in flats:
        t = types.setdefault(_bhk(r["flat_type"]), {"type": _bhk(r["flat_type"]), "units": 0, "sold": 0, "unsold": 0,
                                                     "area_sold": 0, "list_value": 0, "agreement_value": 0})  # fmt: skip
        t["units"] += 1
        t["unsold"] += r["status"] in ("Available", "Hold")
    for r in sold_rows:
        t = types.setdefault(_bhk(r["flat_type"]), {"type": _bhk(r["flat_type"]), "units": 0, "sold": 0, "unsold": 0,
                                                     "area_sold": 0, "list_value": 0, "agreement_value": 0})  # fmt: skip
        t["sold"] += 1
        t["area_sold"] += r["area"]
        t["list_value"] += r["list_value"]
        t["agreement_value"] += r["agreement_value"]
    for t in types.values():
        a = t["area_sold"]
        t["sold_pct"] = round(100 * t["sold"] / t["units"], 1) if t["units"] else 0
        t["list_rate"] = round(t["list_value"] / a) if a else 0
        t["realised_rate"] = round(t["agreement_value"] / a) if a else 0
        t["discount"] = t["list_value"] - t["agreement_value"]
    area = sum(r["area"] for r in sold_rows)
    agv, lv = sum(r["agreement_value"] for r in sold_rows), sum(r["list_value"] for r in sold_rows)
    totals = {"types": len(types), "sold": len(sold_rows), "area_sold": area,
              "avg_realised_rate": round(agv / area) if area else 0, "avg_discount": round((lv - agv) / len(sold_rows)) if sold_rows else 0}  # fmt: skip
    keep = (
        "booking_id",
        "booking_number",
        "customer_id",
        "customer_name",
        "flat",
        "flat_type",
        "area",
        "project",
        "project_id",
        "tower",
        "tower_id",
        "list_rate",
        "list_value",
        "agreement_value",
        "agreed_rate",
        "discount",
    )
    rows = [{k: r.get(k) for k in keep} | {"k_type": _bhk(r["flat_type"]), "k_cube": ["types", "sold", *(["rate", "discount"] if p5 else [])],
                 "_d": {"title": f"{r.get('customer_name') or '—'} · {(r.get('flat') or '')}", "sub": r["flat_type"],
                        "link": f"/bookings/{r['booking_id']}", "figs": [["Area sq ft", r["area"], "", "n"]]}} for r in sold_rows]  # fmt: skip
    pairs = [("Σ area sold = classic Realised rate", sum(t["area_sold"] for t in types.values()), area)]
    if p5:
        pairs.append(
            ("Σ total before GST = classic Realised rate", sum(t["agreement_value"] for t in types.values()), agv)
        )
    out = _shell("INV-3", "Flat-type Mix & Rate Realisation", "Which flat types sell, and at what real rate?", user,
                 [("Sold %", "Live bookings ÷ all flats of the type."),
                  *([("Realised rate", "Σ total before GST ÷ Σ sold area, weighted by area (the classic Realised rate)."),
                     ("Discount", "List value − total before GST.")] if p5 else [])],
                 totals=totals, types=sorted(types.values(), key=lambda t: t["type"]), rows=rows, items=rows,
                 insights=_ins3(types, p5), pairs=pairs)  # fmt: skip
    return out if p5 else _no_deal(out)


def _no_deal(x):
    """REQ-854: a viewer without P5 gets no figure derived from a booking's total deal (keys removed, no label)."""
    if isinstance(x, dict):
        return {
            k: _no_deal(v)
            for k, v in x.items()
            if k not in DEAL_KEYS and k not in ("avg_realised_rate", "avg_discount", "list_value")
        }
    if isinstance(x, list):
        return [_no_deal(v) for v in x]
    return x


def _ins3(types: dict, p5: bool) -> list[str]:
    if not types:
        return ["No flats match these filters."]
    best = max(types.values(), key=lambda t: t["sold_pct"])
    out = [f"{best['type']} sells best: {best['sold_pct']}% of its {best['units']} flats are booked."]
    slow = min(types.values(), key=lambda t: t["sold_pct"])
    out.append(f"{slow['type']} is slowest at {slow['sold_pct']}%, with {slow['unsold']} unsold.")
    if p5:
        rated = [t for t in types.values() if t["area_sold"]]
        if rated:
            g = max(rated, key=lambda t: t["list_rate"] - t["realised_rate"])
            out.append(f"{g['type']} gives the widest discount per sq ft.")
    return out


# ---------- INV-4 Holds, Blocks & Landowner Units (merges hold-register, landowner) ----------
def _in_7d(r: dict, now) -> bool:
    exp = datetime.fromisoformat(r["hold_expires"]) if r["hold_expires"] else None
    return bool(exp and (exp - now).total_seconds() < 7 * 86400)


async def holds_7d(user: dict, f: dict) -> list[dict]:
    """INV-4's 'Expiring within 7 days' rows, without the rest of INV-4 (PRJ-1 top facts)."""
    now = clock.now()
    return [r | {"in_7d": True} for r in await IV.holds(user, await _ctx(user, "hold-register"))
            if _keep(f)(r) and _in_7d(r, now)]  # fmt: skip


async def inv4(user: dict, f: dict) -> dict:
    holds = [r for r in await IV.holds(user, await _ctx(user, "hold-register")) if _keep(f)(r)]
    special = [r for r in await IV.special(user, await _ctx(user, "landowner")) if _keep(f)(r)]
    out_sale = [r for r in await _flats(user, f, "hold-register") if r["status"] in ("Blocked", "Not for sale")]
    since = {x["id"]: (x.get("hold") or {}).get("created_at")
             async for x in db.flats.find({"id": {"$in": [r["flat_id"] for r in holds]}}, {"_id": 0, "id": 1, "hold.created_at": 1})}  # fmt: skip
    now = clock.now()
    for r in holds:
        r["since"] = clock.day_of(since[r["flat_id"]]) if since.get(r["flat_id"]) else None
        r["in_7d"] = _in_7d(r, now)
        r["k_cube"] = ["hold", *(["expiring"] if r["in_7d"] else [])]
        r["_d"] = {"title": r["flat_code"], "sub": f"Held by {r['held_by']} · expires {r['expires_on'] or '—'}",
                   "link": _link(r), "figs": [["Hours left", r["hours_left"] or 0, "", "n"]]}  # fmt: skip
    for r in out_sale:
        r["k_cube"] = ["blocked" if r["status"] == "Blocked" else "nfs"]
        r["_d"] = {"title": r["flat_code"], "sub": r["status"], "link": _link(r), "figs": []}
    land = [r | {"k_cube": ["landowner"], "_d": {"title": r["flat_code"], "sub": r["kind"], "link": _link(r), "figs": []}}
            for r in special if r["kind"] == "Landowner"]  # fmt: skip
    reasons: dict = {}
    for r in holds:
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    timeline: dict = {}
    for r in holds:
        timeline[r["expires_on"] or "—"] = timeline.get(r["expires_on"] or "—", 0) + 1
    totals = {"on_hold": len(holds), "expiring_7d": sum(r["in_7d"] for r in holds),
              "blocked": sum(r["status"] == "Blocked" for r in out_sale),
              "not_for_sale": sum(r["status"] == "Not for sale" for r in out_sale), "landowner": len(land)}  # fmt: skip
    ch, cs = IV.holds_totals(None, holds), IV.special_totals(None, special)
    items = holds + out_sale + land
    return _shell("INV-4", "Holds, Blocks & Landowner Units", "Which flats are out of sale, and until when?", user,
                  [("On hold", "Flats on hold now, in your inventory view (the classic Hold register)."),
                   ("Expiring within 7 days", "Holds whose expiry falls within the next 7 days (INV-4 window; the classic Hold register uses its own).",),
                   ("Landowner", "Flats in the Landowner owner-share category (the classic Landowner report).")],
                  totals=totals, holds=holds, blocked=out_sale, landowner=land,
                  reasons=sorted(({"reason": k, "n": v} for k, v in reasons.items()), key=lambda x: -x["n"]),
                  timeline=[{"day": k, "n": v} for k, v in sorted(timeline.items())], rows=items, items=items,
                  insights=_ins4(totals),
                  pairs=[("On hold = classic Hold register", len(holds), ch["holds"]),
                         ("Landowner = classic Landowner report", len(land), cs["kinds"].get("Landowner", 0))])  # fmt: skip


def _ins4(t: dict) -> list[str]:
    return [f"{t['on_hold']} flats are on hold; {t['expiring_7d']} lapse within 7 days.",
            f"{t['blocked']} Blocked and {t['not_for_sale']} Not for sale flats are out of sale.",
            f"{t['landowner']} flats belong to the landowner share."]  # fmt: skip


# ---------- INV-5 Parking & Add-ons (merges parking) ----------
async def inv5(user: dict, f: dict) -> dict:
    rows = [r for r in await IV.parking(user, await _ctx(user, "parking"))
            if not f.get("projects") or r["project_id"] in f["projects"]]  # fmt: skip
    slot_flat = {s["id"]: s.get("flat_id") async for s in db.parking_slots.find(
        {"id": {"$in": [r["slot_id"] for r in rows]}}, {"_id": 0, "id": 1, "flat_id": 1})}  # fmt: skip
    flats = {x["id"]: x async for x in db.flats.find(
        {"id": {"$in": [v for v in slot_flat.values() if v]}}, {"_id": 0, "id": 1, "flat_number": 1, "block_id": 1})}  # fmt: skip
    blocks, _ = await IV._names(user["company_id"])
    for r in rows:
        fl = flats.get(slot_flat.get(r["slot_id"])) or {}
        r["tower"] = (blocks.get(fl.get("block_id")) or {}).get("name") or "—"
        r["allotted_to"] = (fl.get("flat_number") or r["booking_number"]) if r["status"] != "Available" else "—"
        r["k_cube"] = ["slots", "allotted" if r["status"] in ("Allotted", "Attached") else "free", "value"]
        r["k_type"] = r["type"]
        r["_d"] = {"title": f"Slot {r['number']}", "sub": f"{r['type']} · {r['status']}",
                   "link": f"/bookings/{r['booking_id']}" if r.get("booking_id") else f"/projects/{r['project_id']}?tab=parking",
                   "figs": [["Value", r["price"], "", "m"]]}  # fmt: skip
    if f.get("towers"):
        names = {blocks[t]["name"] for t in f["towers"] if t in blocks}
        rows = [r for r in rows if r["tower"] in names]
    by_type: dict = {}
    for r in rows:
        g = by_type.setdefault(r["type"], {"type": r["type"], "allotted": 0, "free": 0, "value": 0})
        g["allotted" if r["status"] != "Available" else "free"] += 1
        g["value"] += r["price"]
    by_tower: dict = {}
    for r in rows:
        g = by_tower.setdefault(r["tower"], {"tower": r["tower"], "slots": 0, "allotted": 0})
        g["slots"] += 1
        g["allotted"] += r["status"] != "Available"
    totals = {"slots": len(rows), "allotted": sum(r["status"] in ("Allotted", "Attached") for r in rows),
              "free": sum(r["status"] == "Available" for r in rows), "blocked": sum(r["status"] == "Blocked" for r in rows),
              "value": sum(r["price"] for r in rows)}  # fmt: skip
    classic = IV.parking_totals(None, rows)
    return _shell("INV-5", "Parking & Add-ons", "Parking and extras: allotted, free, and their value", user,
                  [("Allotted", "Slots allotted or attached to a booking."), ("Value", "Σ slot price (the classic Parking inventory)."),
                   ("Add-ons", "Other charges on live bookings, other than GST.")],
                  totals=totals, by_type=sorted(by_type.values(), key=lambda g: g["type"]),
                  by_tower=sorted(by_tower.values(), key=lambda g: g["tower"]), rows=rows, items=rows,
                  addons=await _addons(user, f), insights=_ins5(totals),
                  pairs=[("Slots = classic Parking inventory", len(rows), classic["slots"]),
                         ("Free value = classic Parking inventory",
                          sum(r["price"] for r in rows if r["status"] == "Available"), classic["free_value"])])  # fmt: skip


async def _addons(user: dict, f: dict) -> list[dict]:
    q = {"company_id": user["company_id"], "status": {"$in": ["Active", "Completed"]}}
    if f.get("projects"):
        q["project_id"] = {"$in": f["projects"]}
    out: dict = {}
    async for b in db.bookings.find(
        q, {"_id": 0, "other_charges.name": 1, "other_charges.code": 1, "other_charges.total_paise": 1}
    ):
        for c in b.get("other_charges") or []:
            if "GST" in (c.get("code") or "").upper():
                continue
            name = re.sub(r"\s*\(.*\)$", "", c.get("name") or "—")  # one row per charge, not per receipt
            g = out.setdefault(name, {"charge": name, "n": 0, "amount": 0})
            g["n"] += 1
            g["amount"] += c.get("total_paise") or 0
    return sorted(out.values(), key=lambda g: -g["amount"])


def _ins5(t: dict) -> list[str]:
    if not t["slots"]:
        return ["No parking slots match these filters."]
    return [f"{t['allotted']} of {t['slots']} slots are allotted; {t['free']} are free.",
            f"{round(100 * t['allotted'] / t['slots'])}% of parking is taken."]  # fmt: skip


BUILDERS = {"INV-1": inv1, "INV-2": inv2, "INV-3": inv3, "INV-4": inv4, "INV-5": inv5}
