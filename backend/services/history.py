"""B2 Global History (REQ-911…920): read-only view over audit_logs + audit_logs_archive. Plain-language rows,
cursor pages (never a full load), privacy that follows the viewer (P5 / KYC / secrets), server-side only."""

import asyncio
import base64
import json
import re
from datetime import datetime, timedelta

from db import db
from services import clock
from services.audit_diff import MASKED, MODULES, SENSITIVE, changed_fields, fmt_change_value

P5_PERM = "reports.cash_vs_account.view"
LEAK = re.compile(r"p5|cash|counter", re.I)
P5_TYPES = ["contra_entry"]
# Rows about a P5-only record (a P5-mode receipt, a contra entry, a P5 number / question) are never sent to a
# viewer without P5; the same filter is used by list, count, record, around, detail and exports.
P5_NOR = [
    {"after.payment_mode_name": "Cash"},
    {"before.payment_mode_name": "Cash"},
    {"after.payment_mode_code": "CASH"},
    {"before.payment_mode_code": "CASH"},
    {"after.mode": "CASH"},
    {"after.share": "Cash"},
    {"record_label": {"$regex": "^P5"}},
    {"entity_type": {"$in": P5_TYPES}},
    {"action": {"$regex": "cash|p5|counter", "$options": "i"}},
]
LIST_PROJ = {
    "_id": 0,
    **{k: 1 for k in ("id", "created_at", "actor_id", "actor_name", "user_name", "actor_type", "action", "module_name",
                      "entity_type", "entity_id", "record_label", "changed_fields", "snapshot_ctx", "as_of")},
}  # fmt: skip
DETAIL_PROJ = {**LIST_PROJ, "ip": 1, "request_id": 1, "before": 1, "after": 1}
KINDS = {
    "created": ("Created", r"\.(create|post|upload|generated|attach|convert|request|add|import)$"),
    "edited": (
        "Edited",
        r"\.(update|save|edit|pricing|pricing_setup|cost|bulk_edit|revise|transfer|assign|"
        r"agreement_revision|follow_up|kyc_status|stage|website|rename)$",
    ),  # fmt: skip
    "deleted": ("Deleted", r"\.(delete|deactivate|remove|purge|[a-z_]*_purged)$"),
    "cancelled": ("Cancelled", r"\.(cancel|cancelled)$"),
    "approved": ("Approved", r"\.(approve|approved)$"),
    "voided": ("Voided / reversed", r"\.(void|voided|reverse|reversed|bounce)$"),
    "status": (
        "Status changed",
        r"\.(status|clear|complete|stage_complete|held|released|enable|disable|[a-z_]*_done)$",
    ),
    "permission": ("Permission changed", r"^(role|permission)\.|\.(section_access|access_update|permissions)$"),
    "login": (
        "Login & security settings",
        r"^(auth|login|mfa|password|session|security)\.|\.(login|logout|mfa[a-z_]*)$",
    ),
}
VERBS = {
    "create": "created", "post": "recorded", "update": "edited", "save": "saved", "edit": "edited",
    "delete": "deleted", "deactivate": "deactivated", "cancel": "cancelled", "approve": "approved",
    "void": "voided", "reverse": "reversed", "bounce": "marked bounced", "clear": "cleared",
    "status": "changed the status of", "complete": "completed", "stage_complete": "completed a stage on",
    "generated": "generated", "attach": "attached", "upload": "uploaded", "export": "exported",
    "pricing": "re-priced", "cost": "costed", "held": "put a hold on", "released": "released",
    "assign": "assigned", "convert": "converted", "section_access": "changed section access of",
    "access_update": "changed access of", "login": "signed in", "kyc_status": "changed KYC status of",
}  # fmt: skip
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
LIMIT_MAX = 100


def sees_p5(user: dict) -> bool:
    return bool(user.get("is_super_admin")) or user.get("role_name") == "Super Admin" or P5_PERM in user["permissions"]


def enc(phase: str, row: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps([phase, row["created_at"], row["id"]]).encode()).decode()


def dec(cursor: str | None):
    if not cursor:
        return "hot", None
    p, t, i = json.loads(base64.urlsafe_b64decode(cursor.encode()))
    return p, (t, i)


def _csv(v) -> list[str]:
    return [x for x in (v or "").split(",") if x]


async def _record_ids(cid: str, q: str) -> dict:
    """A record number / name / id → the ids whose rows tell its story (REQ-914)."""
    s = q.strip()
    rx = {"$regex": f"^{re.escape(s)}$", "$options": "i"}
    found = {"entity": {s}, "booking": set(), "flat": set()}
    for coll, keys, kind in (
        (db.bookings, ("booking_number", "id"), "booking"),
        (db.flats, ("flat_number", "code", "id"), "flat"),
        (db.customers, ("customer_code", "full_name", "phone", "id"), "entity"),
        (db.payments, ("receipt_number", "id"), "entity"),
        (db.leads, ("lead_number", "name", "phone", "id"), "entity"),
        (db.users, ("email", "name", "id"), "entity"),
        (db.projects, ("code", "name", "id"), "entity"),
    ):
        async for d in coll.find({"company_id": cid, "$or": [{k: rx} for k in keys]}, {"_id": 0, "id": 1}).limit(50):
            found[kind].add(d["id"])
            found["entity"].add(d["id"])
    return found


async def _scope_ids(cid: str, project_id: str | None, tower_id: str | None) -> dict:
    fq = {"company_id": cid, **({"block_id": tower_id} if tower_id else {"project_id": project_id})}
    flats = [f["id"] async for f in db.flats.find(fq, {"_id": 0, "id": 1})]
    books = [
        b["id"] async for b in db.bookings.find({"company_id": cid, "flat_id": {"$in": flats}}, {"_id": 0, "id": 1})
    ]
    own = [tower_id] if tower_id else [project_id] + [b["id"] async for b in db.blocks.find(fq, {"_id": 0, "id": 1})]
    return {"entity": set(own) | set(flats) | set(books), "flat": set(flats), "booking": set(books)}


def _ids_or(ids: dict) -> dict:
    return {"$or": [{"entity_id": {"$in": sorted(ids["entity"])}},
                    {"snapshot_ctx.booking_id": {"$in": sorted(ids["booking"])}},
                    {"snapshot_ctx.flat_id": {"$in": sorted(ids["flat"])}}]}  # fmt: skip


async def build_query(user: dict, f: dict) -> dict:
    """Filters (REQ-913) → one Mongo query; the viewer's privacy filter is part of it, so counts agree with rows."""
    cid = user["company_id"]
    ands: list[dict] = [{"company_id": cid}]
    if not sees_p5(user):
        ands.append({"$nor": P5_NOR})
    if people := _csv(f.get("people")):
        ors = [
            {"actor_id": {"$in": [p for p in people if p != "system"]}},
            {"entity_id": {"$in": people}, "action": {"$regex": "^staff\\."}},
        ]  # B3: approvals / PIN rows about them
        if "system" in people:
            ors.append({"actor_id": {"$in": [None, "system"]}})
        ands.append({"$or": ors})
    if mods := _csv(f.get("modules")):
        ands.append({"module_name": {"$in": mods}})
    if types := _csv(f.get("entity_types")):
        ands.append({"entity_type": {"$in": types}})
    if kinds := [k for k in _csv(f.get("kinds")) if k in KINDS]:
        ands.append({"$or": [{"action": {"$regex": KINDS[k][1]}} for k in kinds]})
    if fields := _csv(f.get("fields")):
        ands.append({"changed_fields.field": {"$in": fields}})
    if f.get("project_id") or f.get("tower_id"):
        ands.append(_ids_or(await _scope_ids(cid, f.get("project_id"), f.get("tower_id"))))
    if f.get("q"):
        ids = await _record_ids(cid, f["q"])
        ands.append({"$or": [_ids_or(ids), {"record_label": f["q"].strip()}]})
    if f.get("date_from") or f.get("date_to"):
        rng = {}
        if df := f.get("date_from"):
            rng["$gte"] = df if len(df) > 10 else clock.day_start_utc(df)
        if dt := f.get("date_to"):
            rng["$lte"] = dt if len(dt) > 10 else clock.day_end_utc(dt)
        ands.append({"created_at": rng})
    return {"$and": ands}


LOGIN_PROJ = {"_id": 0, "id": 1, "created_at": 1, "email": 1, "user_id": 1, "success": 1, "reason": 1, "ip": 1,
              "user_agent": 1, "event": 1}  # fmt: skip
REASONS = {
    "wrong_password": "wrong password", "invalid_credentials": "no such account", "locked": "account locked",
    "locked_now": "locked after too many tries", "locked_pair": "too many tries from this place",
    "demo_disabled": "demo sign-in is off", "first_launch_lockdown": "first-launch lock", "mfa_failed": "wrong code",
    "pin_wrong": "wrong PIN", "pin_unknown": "no such staff login", "pin_locked": "PIN locked",
    "pin_locked_now": "locked after 5 wrong PINs", "pin_pending": "request waiting for approval",
    "pin_rejected": "request not approved", "pin_inactive": "login deactivated",
}  # fmt: skip
PLAIN = {  # B3 REQ-969: staff access rows in plain words
    "admin.launch_reset": "Launch reset",  # LR2c: the history row offers the summary PDF
    "staff.request": "Requested staff access", "staff.approve": "Approved staff request",
    "staff.reject": "Rejected staff request", "staff.pin_set": "PIN set", "staff.pin_reset": "PIN reset",
    "staff.pin_change": "PIN changed", "staff.locked": "Locked after 5 wrong PINs", "staff.unlock": "Unlocked",
    "company.code_set": "Company code set", "company.code_change": "Company code changed",
    "staff.pin_reset_email": "PIN reset by email", "staff.pin_reset_platform": "PIN reset by BillPe platform",
    "company.create": "Company created", "company.suspend": "Company suspended",
    "company.reactivate": "Company reactivated", "session.minted": "Preview test session started",
    "booking.cash_limit_crossed": "Cash limit crossed", "booking.cash_in_agreement": "Cash in agreement value chosen",
    "booking.cash_in_agreement_followed": "Agreement value follows the edited cash",
    "company.cash_popup_default": "Ignore made the default for cash in agreement value",
    "company.cash_popup_on": "Cash in agreement value question turned on",
}  # fmt: skip
NON_LOGIN = ("entity_types", "fields", "project_id", "tower_id")


async def build_login_query(user: dict, f: dict) -> dict | None:
    """B2b REQ-925: staff sign-in / sign-out / failed rows (login_events) in the same list; None = filters exclude them."""
    if any(f.get(k) for k in NON_LOGIN):
        return None
    if (mods := _csv(f.get("modules"))) and "Sign-in" not in mods:
        return None
    if (kinds := _csv(f.get("kinds"))) and "login" not in kinds:
        return None
    from services.platform import login_scope

    ands: list[dict] = [{"account_id": {"$exists": False}}, login_scope(user)]  # MC2 REQ-1030: own company only
    if people := [p for p in _csv(f.get("people")) if p != "system"]:
        ands.append({"user_id": {"$in": people}})
    elif _csv(f.get("people")):
        return None
    if f.get("q"):
        ids = await _record_ids(user["company_id"], f["q"])
        ands.append({"$or": [{"user_id": {"$in": sorted(ids["entity"])}}, {"email": f["q"].strip().lower()}]})
    if f.get("date_from") or f.get("date_to"):
        rng = {}
        if df := f.get("date_from"):
            rng["$gte"] = df if len(df) > 10 else clock.day_start_utc(df)
        if dt := f.get("date_to"):
            rng["$lte"] = dt if len(dt) > 10 else clock.day_end_utc(dt)
        ands.append({"created_at": rng})
    return {"$and": ands}


def _after(cur) -> dict:
    t, i = cur
    return {"$or": [{"created_at": {"$lt": t}}, {"created_at": t, "id": {"$lt": i}}]}


PHASES = (("hot", "audit_logs", "login_events"), ("arch", "audit_logs_archive", "login_events_archive"))


async def page(user: dict, f: dict, cursor: str | None, limit: int, archive: bool) -> dict:
    """Newest first. Changes and sign-ins are merged in one order; the archive continues after the hot rows.
    Each source reads at most limit+1 rows, so a page never loads a collection."""
    q, lq = await build_query(user, f), await build_login_query(user, f)
    phase, cur = dec(cursor)
    out: list[dict] = []
    for ph, coll, lcoll in PHASES:
        if ph == "arch" and not archive:
            break
        if phase == "arch" and ph == "hot":
            continue
        c = cur if ph == phase else None
        need = limit - len(out)
        rows = []
        for name, qq, proj, src in ((coll, q, LIST_PROJ, "audit"), (lcoll, lq, LOGIN_PROJ, "login")):
            if qq is None:
                continue
            qq = {"$and": [qq, _after(c)]} if c else qq
            for r in (
                await db[name].find(qq, proj).sort([("created_at", -1), ("id", -1)]).limit(need + 1).to_list(need + 1)
            ):
                rows.append({**r, "_src": src, "archived": ph == "arch"})
        rows.sort(key=lambda r: (r["created_at"], r["id"]), reverse=True)
        out += rows[:need]
        if len(rows) > need:
            return {"rows": out, "next_cursor": enc(ph, out[-1])}
        if len(out) >= limit:
            return {"rows": out, "next_cursor": enc(ph, out[-1]) if (archive and ph == "hot") else None}
    return {"rows": out, "next_cursor": None}


def person_code(u: dict) -> str:
    return u.get("employee_code") or "U-" + u["id"][:6].upper()


async def lookups(cid: str, rows: list[dict]) -> dict:
    """One batched $in read per page: people (name · role · phone · person ID, as they are today) and names behind ids."""
    uids = {r.get("actor_id") or r.get("user_id") for r in rows} - {None, "system"}
    ids = {v for r in rows for c in r.get("changed_fields") or [] for v in (c.get("old"), c.get("new"))
           if isinstance(v, str) and UUID.match(v)}  # fmt: skip
    ids |= {r["entity_id"] for r in rows if not r.get("record_label") and UUID.match(str(r.get("entity_id") or ""))}
    ids |= {v for r in rows for v in (r.get("snapshot_ctx") or {}).values() if isinstance(v, str) and UUID.match(v)}
    roles = {x["id"]: x["name"] async for x in db.roles.find({}, {"_id": 0, "id": 1, "name": 1})}
    people = {}
    proj = {"_id": 0, "id": 1, "name": 1, "role_id": 1, "phone": 1, "employee_code": 1}
    async for u in db.users.find({"id": {"$in": sorted(uids | ids)}}, proj):
        people[u["id"]] = {"name": u["name"], "role": roles.get(u.get("role_id")), "phone": u.get("phone"),
                           "code": person_code(u)}  # fmt: skip
    names = {k: v["name"] for k, v in people.items()}
    if ids - set(names):
        for coll, key in ((db.projects, "name"), (db.blocks, "name"), (db.flats, "flat_number"),
                          (db.customers, "full_name"), (db.bookings, "booking_number"), (db.roles, "name")):  # fmt: skip
            async for d in coll.find({"id": {"$in": sorted(ids - set(names))}}, {"_id": 0, "id": 1, key: 1}):
                names[d["id"]] = d.get(key) or d["id"]
    return {"people": people, "names": names}


def ist(v: str | None) -> str | None:
    if not v:
        return v
    try:
        dt = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return v
    if dt.tzinfo is None:
        return dt.strftime("%d %b %Y")
    return dt.astimezone(clock.IST).strftime("%d %b %Y, %I:%M %p")


def _value(c: dict, v, names: dict):
    if c.get("kind") == "masked" or (SENSITIVE.search(c.get("field") or "") and "masked" not in (c.get("field") or "")):
        return MASKED if v not in (None, "") else "—"
    if isinstance(v, str) and v in names:
        return names[v]
    if isinstance(v, list) and all(isinstance(x, str) for x in v):
        return ", ".join(names.get(x, x) for x in v) or "—"
    if c.get("kind") == "date" and isinstance(v, str):
        return ist(v) if "T" in v else ist(v[:10])
    return fmt_change_value(c, v)


def _plain_action(r: dict) -> str:
    if r["action"] in PLAIN:
        return PLAIN[r["action"]]
    verb = r["action"].rsplit(".", 1)[-1]
    noun = (r.get("module_name") or MODULES.get(r.get("entity_type") or "", "")) or (r.get("entity_type") or "record")
    return f"{VERBS.get(verb, verb.replace('_', ' '))} {noun.lower()}".strip()


def kind_of(action: str) -> str:
    return next((k for k, (_l, rx) in KINDS.items() if re.search(rx, action)), "other")


def mask_id(v: str | None) -> str:
    """REQ-926: the typed identifier of an unknown sign-in, masked ("98•••••210", "ra•••@kkt.in")."""
    v = (v or "").strip()
    if "@" in v:
        n, d = v.split("@", 1)
        return f"{n[:2]}•••@{d}"
    return f"{v[:2]}•••••{v[-3:]}" if len(v) > 5 else "•••"


def device(ua: str | None) -> str:
    ua = ua or ""
    b = next((n for k, n in (("Edg/", "Edge"), ("OPR/", "Opera"), ("Chrome/", "Chrome"), ("Firefox/", "Firefox"),
                             ("Safari/", "Safari")) if k in ua), "Browser")  # fmt: skip
    o = next((n for k, n in (("Android", "Android"), ("iPhone", "iPhone"), ("iPad", "iPad"), ("Windows", "Windows"),
                             ("Mac OS", "Mac"), ("Linux", "Linux")) if k in ua), "unknown device")  # fmt: skip
    return f"{b} on {o}" if ua else "—"


def _short(v: str | None) -> str | None:
    return f"#{v[:8]}" if v and UUID.match(v) else v


def _who(r: dict, look: dict) -> dict:
    pid = r.get("actor_id") or r.get("user_id")
    if p := look["people"].get(pid):
        return {"id": pid, **p}
    if r.get("_src") == "login":
        return {"id": None, "name": "Unknown", "role": None, "phone": None, "code": mask_id(r.get("email"))}
    if pid in (None, "system"):
        return {"id": "system", "name": f"System — {job_name(r)}", "role": "System", "phone": None, "code": None}
    return {"id": pid, "name": r.get("user_name") or r.get("actor_name") or "Former user", "role": None, "phone": None,
            "code": None}  # fmt: skip


JOBS = [  # REQ-922: display only — which automatic job wrote a System row (stored actor_name wins when it is specific)
    (r"^reminder\.", "Reminder automation"), (r"^message\.", "Messaging queue"), (r"\.sla_breach$", "SLA job"),
    (r"hold_expired$|^hold\.", "Hold expiry"), (r"^document\.generated$", "Document generator"),
    (r"^tester\.", "Test clean-up"), (r"^flat\.status$", "Inventory automation"), (r"^audit\.archive", "Audit archive"),
    (r"^(numbering|payment_modes|bank_accounts)\.", "Company setup"),
    (r"\.(create|bulk_generate|generate_flats)$", "Company setup"),
]  # fmt: skip


def job_name(r: dict) -> str:
    nm = (r.get("actor_name") or r.get("user_name") or "").strip()
    if nm and nm.lower() not in ("system", "system job"):
        return nm
    return next((j for rx, j in JOBS if re.search(rx, r.get("action") or "")), "Automatic job")


def shape_login(r: dict, look: dict, full: bool) -> dict:
    ok, reason, ev = r.get("success"), r.get("reason") or "", r.get("event")
    act = ("Signed out" if ev == "sign_out" else "Signed in (waiting for the code)" if reason.endswith("mfa_pending")
           else "Signed in (must set a new PIN)" if reason == "pin_temp_ok" else "Signed in" if ok
           else "Sign-in failed")  # fmt: skip
    changes = [{"field": "ip", "label": "IP", "old": None, "new": r.get("ip") or "—"},
               {"field": "device", "label": "Device", "old": None, "new": device(r.get("user_agent"))}]  # fmt: skip
    if not ok:
        changes.append(
            {"field": "reason", "label": "Why", "old": None, "new": REASONS.get(reason, reason.replace("_", " "))}
        )
    out = {"id": r["id"], "at": r["created_at"], "at_ist": ist(r["created_at"]), "person": _who(r, look),
           "action": act, "kind": "login", "module": "Sign-in", "record": {"type": "sign_in", "id": None, "label": act},
           "changes": changes, "changes_total": len(changes), "archived": bool(r.get("archived"))}  # fmt: skip
    if full:
        out |= {"as_of": None, "request_id": None, "ip": r.get("ip"), "context": {}}
    return out


def shape(r: dict, viewer: dict, look: dict, full: bool = False) -> dict | None:
    """One row in plain words for this viewer; None if nothing about it may be shown to them."""
    if r.get("_src") == "login":
        return shape_login(r, look, full)
    p5 = sees_p5(viewer)
    ch = r.get("changed_fields")
    if ch is None:
        ch = changed_fields(r.get("before"), r.get("after"))
    changes = []
    for c in ch:
        old, new = _value(c, c.get("old"), look["names"]), _value(c, c.get("new"), look["names"])
        item = {"field": c.get("field"), "label": c.get("label") or c.get("field"), "old": old, "new": new}
        if not p5 and LEAK.search(json.dumps(item, ensure_ascii=False, default=str)):
            continue
        changes.append(item)
    out = {
        "id": r["id"],
        "at": r["created_at"],
        "at_ist": ist(r["created_at"]),
        "person": _who(r, look),
        "action": _plain_action(r),
        "kind": kind_of(r["action"]),
        "module": r.get("module_name") or MODULES.get(r.get("entity_type") or "", r.get("entity_type")),
        "record": {
            "type": r.get("entity_type"),
            "id": r.get("entity_id"),
            "label": r.get("record_label") or look["names"].get(r.get("entity_id")) or _short(r.get("entity_id")),
        },  # fmt: skip
        "changes": changes if full else changes[:3],
        "changes_total": len(changes),
        "archived": bool(r.get("archived")),
    }
    if full:
        out |= {"as_of": r.get("as_of"), "request_id": r.get("request_id"), "ip": r.get("ip"),
                "context": {k: look["names"].get(v, v) for k, v in (r.get("snapshot_ctx") or {}).items() if v}}  # fmt: skip
    if not p5 and LEAK.search(json.dumps({k: out[k] for k in ("action", "module", "record")}, default=str)):
        return None  # fail closed: a label that still hints at P5 hides the row
    return out


async def shaped_page(user: dict, f: dict, cursor: str | None, limit: int, archive: bool) -> dict:
    pg = await page(user, f, cursor, limit, archive)
    look = await lookups(user["company_id"], pg["rows"])
    items = [s for r in pg["rows"] if (s := shape(r, user, look))]
    return {"items": items, "next_cursor": pg["next_cursor"]}


async def find_one(user: dict, row_id: str) -> dict | None:
    q = await build_query(user, {})
    for _ph, coll, lcoll in PHASES:
        if r := await db[coll].find_one({"$and": [q, {"id": row_id}]}, DETAIL_PROJ):
            return {**r, "archived": _ph == "arch"}
        if r := await db[lcoll].find_one({"id": row_id, "account_id": {"$exists": False}}, LOGIN_PROJ):
            return {**r, "_src": "login", "archived": _ph == "arch"}
    return None


async def rows_where(user: dict, extra: dict, limit: int, asc: bool = True, logins: dict | None = None) -> list[dict]:
    """Record story / person ±30 min: both collections, oldest first, privacy applied; `logins` adds sign-ins (as page)."""
    q = {"$and": [await build_query(user, {}), extra]}
    d = 1 if asc else -1

    async def read(ph: str, name: str, qq: dict, proj: dict, src: str) -> list[dict]:
        found = await db[name].find(qq, proj).sort([("created_at", d), ("id", d)]).limit(limit).to_list(limit)
        return [{**r, "_src": src, "archived": ph == "arch"} for r in found]

    reads = [(ph, coll, q, LIST_PROJ, "audit") for ph, coll, _l in PHASES]
    if lq := logins and await build_login_query(user, {}):
        reads += [(ph, lcoll, {"$and": [lq, logins]}, LOGIN_PROJ, "login") for ph, _c, lcoll in PHASES]
    rows = [r for part in await asyncio.gather(*(read(*x) for x in reads)) for r in part]  # HA-r1: in parallel
    rows.sort(key=lambda r: (r["created_at"], r["id"]), reverse=not asc)
    return rows[:limit]


def window(at: str, minutes: int = 30) -> tuple[str, str]:
    dt = datetime.fromisoformat(at.replace("Z", "+00:00"))
    return (dt - timedelta(minutes=minutes)).isoformat(), (dt + timedelta(minutes=minutes)).isoformat()


async def activity(user: dict, pid: str) -> dict:
    """B2b REQ-928: last sign-in + change counts today / this week / this month by module (IST), privacy applied."""
    now = datetime.now(clock.IST)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    starts = {"today": today, "week": today - timedelta(days=today.weekday()), "month": today.replace(day=1)}
    counts = {}
    for k, st in starts.items():
        f = {"people": pid, "date_from": st.date().isoformat()}  # the same filters /history/count gets
        q, lq = await build_query(user, f), await build_login_query(user, f)
        agg: dict = {}
        for _ph, coll, lcoll in PHASES:
            pipe = [{"$match": q}, {"$group": {"_id": "$module_name", "n": {"$sum": 1}}}]
            async for g in db[coll].aggregate(pipe):
                agg[g["_id"] or "Other"] = agg.get(g["_id"] or "Other", 0) + g["n"]
            if lq is not None and (n := await db[lcoll].count_documents(lq)):
                agg["Sign-in"] = agg.get("Sign-in", 0) + n
        counts[k] = {"total": sum(agg.values()), "by_module": dict(sorted(agg.items(), key=lambda x: -x[1])),
                     "date_from": f["date_from"]}  # fmt: skip
    last = await db.login_events.find_one({"user_id": pid, "success": True, "event": {"$ne": "sign_out"},
                                           "reason": {"$in": ["ok", "ok_pin"]}}, LOGIN_PROJ, sort=[("created_at", -1)])  # fmt: skip
    look = await lookups(user["company_id"], [{"actor_id": pid}])
    return {"person": {"id": pid, **(look["people"].get(pid) or {"name": "Unknown"})}, "counts": counts,
            "last_sign_in": last and {"at": last["created_at"], "at_ist": ist(last["created_at"]), "ip": last.get("ip"),
                                      "device": device(last.get("user_agent"))}}  # fmt: skip
