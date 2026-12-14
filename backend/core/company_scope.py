"""Leaf (MC1): the company guard. One request-scoped company context + one scoped accessor for every business and
read-model collection. Per collection the guard is in `observe` (record a query that would be unscoped, change
nothing) or `enforce` (add the company to every filter / $match / insert, refuse without a context). Platform access
is explicit: `with platform("reason")`. No project imports except core."""

import contextvars
import functools
import logging
import os
import re
import sys
import time
from contextlib import contextmanager

from core.errors import ApiError
from services import answer_cache as _AC  # BKA3d: read notes + the write version

log = logging.getLogger("kkt.scope")
COMPANY = contextvars.ContextVar("company_id", default=None)
WHERE = contextvars.ContextVar("scope_where", default=None)  # route path or job name (observations only)
PLATFORM = contextvars.ContextVar("platform_reason", default=None)
HIDE_EL = contextvars.ContextVar("hide_el", default=False)  # EL2: a signed-in non-Owner never reads EL history
EL_ACTIONS = re.compile(r"^(el\.|ownerapp\.panic$)")
_READS = frozenset({"find", "find_one", "count_documents", "count", "distinct", "aggregate"})
HOME = {"id": None}  # platform.home_company_id, loaded at startup (services.company_home)

BUSINESS = frozenset(  # fmt: skip
    {
        "allocation_categories",
        "amenities",
        "area_types",
        "audit_logs",
        "audit_logs_archive",
        "bank_accounts",
        "block_types",
        "blocks",
        "bookings",
        "brochure_downloads",
        "brochure_tokens",
        "cash_openings",
        "catalogue_items",
        "charge_types",
        "cms_banners",
        "cms_gallery",
        "cms_media",
        "cms_pages",
        "cms_people",
        "cms_posts",
        "cms_testimonials",
        "communications",
        "construction_photos",
        "construction_stage_plans",
        "construction_stages",
        "contra_entries",
        "counters",
        "customer_merges",
        "customers",
        "demands",
        "doc_numbers",
        "doc_share_links",
        "doc_verifications",
        "document_types",
        "documents",
        "export_jobs",
        "exports",
        "family_members",
        "files",
        "flat_types",
        "flats",
        "floor_plan_templates",
        "generated_documents",
        "history_exports",
        "hold_reasons",
        "import_batches",
        "integrity_reports",
        "jewel_assignments",
        "leads",
        "ledger_entries",
        "letter_queue",
        "loan_disbursements",
        "loan_notices",
        "loan_repayments",
        "media_uploads",
        "message_templates",
        "messages",
        "milestone_templates",
        "notices",
        "notifications",
        "notifications_archive",
        "number_skips",
        "parking_slot_types",
        "parking_slots",
        "payment_modes",
        "payment_plan_assignments",
        "payment_plan_templates",
        "payment_plans",
        "payments",
        "plc_types",
        "portal_accounts",
        "portal_refresh_tokens",
        "powerful_views",
        "project_loans",
        "projects",
        "rate_cards",
        "redis_usage",
        "refresh_tokens",
        "refunds",
        "reminders",
        "report_books",
        "report_presets",
        "report_views",
        "roles",
        "room_types",
        "service_categories",
        "service_requests",
        "service_tickets",
        "settings",
        "site_settings",
        "site_visits",
        "spec_categories",
        "spec_items",
        "staff_requests",
        "owner_app_links",  # OA1
        "owner_app_idempotency",  # BKA3a: the writer lane's (link, key) → answer
        "stage_plan_templates",
        "support_tickets",
        "tower_templates",
        "uploads",
        "user_direct_permissions",
        "user_home_layouts",
        "users",
        "waivers",
    }
)
READ_MODELS = frozenset(  # fmt: skip
    {
        "block_summaries",
        "cache",
        "cache_stamps",
        "customer_summaries",
        "dashboard_snapshots",
        "history_export_chunks",
        "monthly_buckets",
        "project_summaries",
        "report_book_chunks",
        "report_cache",
    }
)
SCOPED = BUSINESS | READ_MODELS
AUDIT = frozenset({"audit_logs", "audit_logs_archive"})
# settings holds both: these keys belong to a company (REQ-1009); every other key is platform-wide (backup, migration,
# seed, integrity, storage …) and is never scoped or stamped
COMPANY_SETTINGS = frozenset(  # fmt: skip
    {
        "alerts_notified",
        "catalogues_version",
        "density_default",
        "example_booking_id",
        "integrity_last_heal",  # MC3 proof: the cached report names the company's bookings
        "integrity_last_report",
        "roles_version",
        "sla_hours",
        "story",
        "story_mode",
        "visit_settings",
    }
)  # pre-cutover company-less rows read as the home company's

LOCK_PHASE = "enforce"  # MC1d: "enforce" — verified collections lock automatically (the static scope check reads it)
GUARD = os.environ.get("COMPANY_GUARD", "on")  # "off" = lab A/B only (no wrapper at all)
MODES: dict[str, str] = {}  # collection → "enforce" | "observe"; absent = observe (refreshed from scope_modes)
STAMP = {"on": False}  # MC1b: stamp the context company on new rows that lack one
OBS: dict[tuple, list] = {}  # (collection, op, kind, site, where) → [count, first_at, last_at]
STATS = {"checked": 0, "noted": 0, "refused": 0, "platform": 0}
_HERE = (
    __file__.rstrip("c"),
    "/motor/",
    "/pymongo/",
    "services/immutable.py",
    "services/money_snapshot.py",
    "contextlib",
)


class CompanyScopeError(ApiError):
    def __init__(self, collection: str, op: str):
        super().__init__(403, "This request has no company — refused", "NO_COMPANY_CONTEXT", {"collection": collection})


@contextmanager
def use_company(company_id: str | None, where: str | None = None):
    t1 = COMPANY.set(company_id)
    t2 = WHERE.set(where) if where else None
    try:
        yield
    finally:
        COMPANY.reset(t1)
        if t2 is not None:
            WHERE.reset(t2)


@contextmanager
def platform(reason: str):
    """Explicit, allow-listed cross-company access (login by platform-unique email, platform jobs, migrations)."""
    t = PLATFORM.set(reason)
    try:
        yield
    finally:
        PLATFORM.reset(t)


def as_platform(reason: str):
    """Decorator form of platform() for a coroutine that must see every company (one storage bucket for all)."""

    def wrap(fn):
        @functools.wraps(fn)
        async def run(*a, **kw):
            with platform(reason):
                return await fn(*a, **kw)

        return run

    return wrap


def mine(company_id: str | None) -> bool:
    """MC2: a loop over every company, run inside one company's job/request context, keeps only that company."""
    ctx = COMPANY.get()
    return ctx is None or PLATFORM.get() is not None or company_id == ctx


def set_company(company_id: str | None) -> None:
    COMPANY.set(company_id)


def _site() -> str:
    f = sys._getframe(3)
    while f is not None and any(h in f.f_code.co_filename for h in _HERE):
        f = f.f_back
    if f is None:
        return "?"
    fn = f.f_code.co_filename
    i = fn.rfind("/backend/")
    return f"{fn[i + 9 :] if i >= 0 else fn}:{f.f_lineno}"


def _note(coll: str, op: str, kind: str) -> None:
    STATS["noted"] += 1
    key = (coll, op, kind, _site(), WHERE.get() or "?")
    now = time.time()
    v = OBS.get(key)
    if v is None:
        if len(OBS) < 20000:
            OBS[key] = [1, now, now]
    else:
        v[0] += 1
        v[2] = now


def _has(flt) -> bool:
    if not isinstance(flt, dict):
        return False
    if "company_id" in flt:
        return True
    if any(_has(x) for x in flt.get("$and") or ()):
        return True
    ors = flt.get("$or")
    return bool(ors) and all(_has(x) for x in ors)


def _cval(coll: str, cid: str):
    return {"$in": [cid, None]} if coll in AUDIT and cid == HOME["id"] else cid


def _inject(coll: str, flt, cid: str) -> dict:
    if not flt:
        return {"company_id": _cval(coll, cid)}
    if "company_id" not in flt:
        return {**flt, "company_id": _cval(coll, cid)}
    if flt["company_id"] == cid:
        return flt
    return {"$and": [flt, {"company_id": cid}]}


def mode(coll: str) -> str:
    return MODES.get(coll, "observe")


def platform_setting(x) -> bool:
    k = x.get("key") if isinstance(x, dict) else None
    if isinstance(k, dict) and isinstance(k.get("$in"), list):
        return all(isinstance(v, str) and v not in COMPANY_SETTINGS for v in k["$in"])
    return isinstance(k, str) and k not in COMPANY_SETTINGS


LOCKED: set = set()  # EL1: locked company ids (company_home.lock_loop every 2 s; the locking worker at once)
SUSPENDED: set = set()  # MC2: suspended company ids (company_home refreshes every 5 s; the console sets it at once)
LOCK_GEN = [0]  # EL1-r2: +1 on every lock/unlock in this worker; a LOCKED read begun before it is dropped


def set_locked(cid: str, on: bool) -> None:
    (LOCKED.add if on else LOCKED.discard)(cid)
    LOCK_GEN[0] += 1
    if on:
        _AC.clear(cid)  # BKA3d: the owner app's kept answers of a locked company go now


def apply_locked(ids, gen: int) -> None:
    """Replace LOCKED with a fresh read — unless a lock/unlock happened here after that read began."""
    if gen != LOCK_GEN[0]:
        return
    LOCKED.clear()
    LOCKED.update(ids)


BOOT = {"done": False}  # the API server loads the lock itself (services.company_home) and sets this at start-up
DEFAULT = {"id": None}  # a process the server did not start (a tool, a test's second process): the home company


def _boot() -> None:
    """MC1d: the first database operation in a process the server did not start loads the lock the way a server
    worker has it — per-collection switches, stamping, and the home company as the default context — so a tool's
    rows carry the company like the server's (instead of landing company-less and hidden by the lock)."""
    BOOT["done"] = True
    if os.environ.get("MC1_STANDALONE") == "off":
        return
    try:
        from pymongo import MongoClient

        cli = MongoClient(os.environ["MONGO_URL"], serverSelectionTimeoutMS=5000)
        d = cli[os.environ["DB_NAME"]]
        modes = {r["collection"]: "enforce" for r in d.scope_modes.find({"mode": "enforce"}, {"collection": 1})}
        stamp_on = bool((d.platform_settings.find_one({"key": "mc1_stamping"}) or {}).get("value"))
        home = (d.platform_settings.find_one({"key": "home_company_id"}) or {}).get("value")
        if not (home and d.companies.find_one({"id": home}, {"_id": 1})):
            first = d.companies.find_one({}, {"id": 1}, sort=[("created_at", 1), ("_id", 1)])
            home = first["id"] if first else None
        cli.close()
    except Exception as e:  # noqa: BLE001 — no lock loaded = observe, as before
        log.warning("company lock: stand-alone load failed: %s", e)
        return
    MODES.clear()
    MODES.update(modes)
    STAMP["on"] = stamp_on
    HOME["id"] = HOME["id"] or home
    DEFAULT["id"] = home


def _cid() -> str | None:
    if not BOOT["done"]:
        _boot()
    return COMPANY.get() or DEFAULT["id"]


def scope_filter(coll: str, op: str, flt):
    """The one decision point: returns the filter to send (observe: unchanged)."""
    if not BOOT["done"]:
        _boot()
    STATS["checked"] += 1
    if (
        coll in ("audit_logs", "audit_logs_archive") and op in _READS and HIDE_EL.get()
    ):  # EL2: el.* rows: the Owner only
        hide = {"action": {"$not": EL_ACTIONS}}
        flt = {**flt, **hide} if "action" not in (flt or {}) else {"$and": [flt, hide]}
    if PLATFORM.get() is not None or (coll == "settings" and platform_setting(flt)):
        STATS["platform"] += 1
        return flt
    cid = _cid()
    if MODES.get(coll) != "enforce":
        if cid is None:
            _note(coll, op, "no-context")
        elif not _has(flt):
            _note(coll, op, "unscoped")
        return flt
    if cid is None:
        STATS["refused"] += 1
        site = _site()
        log.warning("refused %s.%s with no company context at %s (%s)", coll, op, site, WHERE.get())
        _note(coll, op, "refused")
        raise CompanyScopeError(coll, op)
    return _inject(coll, flt, cid)


def stamp(coll: str, doc: dict) -> dict:
    """New rows carry the company (MC1b on; enforce always)."""
    if not isinstance(doc, dict) or doc.get("company_id") is not None or PLATFORM.get() is not None:
        return doc
    if coll == "settings" and platform_setting(doc):
        return doc
    cid = _cid()
    if "company_id" in doc and cid is None:  # explicitly company-less with no context: written as asked, recorded
        _note(coll, "insert", "no-context")
        return doc
    if MODES.get(coll) == "enforce":
        if cid is None:
            STATS["refused"] += 1
            _note(coll, "insert", "refused")
            raise CompanyScopeError(coll, "insert")
        doc["company_id"] = cid
    elif cid is None:
        _note(coll, "insert", "no-context")
    elif STAMP["on"]:
        doc["company_id"] = cid
    else:
        _note(coll, "insert", "unstamped")
    return doc


def _upsert_stamp(coll: str, update, kw: dict, flt=None):
    """An upsert whose filter has no company gets it on insert ($setOnInsert), once stamping is on."""
    if not kw.get("upsert") or not isinstance(update, dict) or PLATFORM.get() is not None:
        return update
    if coll == "settings" and platform_setting(flt):
        return update
    cid = _cid()
    if cid is None or not (STAMP["on"] or MODES.get(coll) == "enforce"):
        return update
    if any(isinstance(v, dict) and "company_id" in v for v in update.values()):
        return update
    if not any(k.startswith("$") for k in update):
        return update  # replacement document: stamped by replace_one
    return {**update, "$setOnInsert": {**(update.get("$setOnInsert") or {}), "company_id": cid}}


def _pipeline(coll: str, pipeline: list) -> list:
    first = pipeline[0] if pipeline else {}
    if isinstance(first, dict) and set(first) & {"$collStats", "$indexStats", "$currentOp", "$listSessions"}:
        return pipeline
    m = first.get("$match") if isinstance(first, dict) else None
    out = scope_filter(coll, "aggregate", m if m is not None else {})
    if out is m or (m is None and out == {}):
        return pipeline
    if m is not None:
        return [{"$match": out}, *pipeline[1:]]
    return [{"$match": out}, *pipeline]


def _split(a: tuple, k: dict, pos: int = 0):
    """→ (filter, args-without-filter, kwargs-without-filter, where it came from)."""
    if len(a) > pos:
        return a[pos], a, k, "a"
    if "filter" in k:
        return k["filter"], a, k, "k"
    return None, a, k, None


def _put(flt, a: tuple, k: dict, src, pos: int = 0):
    if src == "a":
        return (*a[:pos], flt, *a[pos + 1 :]), k
    k = dict(k)
    k["filter"] = flt
    return a, k


async def _retry_upsert(fn, a, k):
    """Two concurrent upserts of a new key: the loser gets a duplicate-key error. MongoDB retries that itself only when
    the filter names every field of the unique index; per-company indexes add company_id, which an observe-mode filter
    does not carry yet — so retry once here (the row exists now, the retry matches it)."""
    from pymongo.errors import DuplicateKeyError

    try:
        return await fn(*a, **k)
    except DuplicateKeyError:
        return await fn(*a, **k)


class ScopedCollection:
    """Wraps a motor / pymongo collection (or a Guarded / Demands wrapper). Everything else passes through."""

    __slots__ = ("_c", "_n")

    def __init__(self, inner, name: str):
        object.__setattr__(self, "_c", inner)
        object.__setattr__(self, "_n", name)

    def __getattr__(self, item):
        return getattr(self._c, item)

    @property
    def __class__(self):  # isinstance(x, GuardedCollection) keeps working through the wrapper (raw() is wrapped too)
        return type(self._c)

    def __getitem__(self, item):
        return self._c[item]

    def __eq__(self, other):
        return isinstance(other, ScopedCollection) and other._c == self._c

    def __hash__(self):
        return hash(self._n)

    def _f(self, op: str, a, k, pos: int = 0):
        flt, a, k, src = _split(a, k, pos)
        new = scope_filter(self._n, op, flt if flt is not None else {})
        if new is flt or (flt is None and new == {}):
            return a, k
        return _put(new, a, k, src or "k", pos)

    def find(self, *a, **k):
        a, k = self._f("find", a, k)
        _AC.saw(self._n)
        return self._c.find(*a, **k)

    def find_one(self, *a, **k):
        if a and not isinstance(a[0], dict) and a[0] is not None:
            a = ({"_id": a[0]}, *a[1:])
        a, k = self._f("find_one", a, k)
        _AC.saw(self._n)
        return self._c.find_one(*a, **k)

    def find_raw_batches(self, *a, **k):
        a, k = self._f("find", a, k)
        _AC.saw(self._n)
        return self._c.find_raw_batches(*a, **k)

    def count_documents(self, *a, **k):
        a, k = self._f("count_documents", a, k)
        _AC.saw(self._n)
        return self._c.count_documents(*a, **k)

    def estimated_document_count(self, *a, **k):
        _AC.saw(self._n)
        if MODES.get(self._n) == "enforce" and PLATFORM.get() is None:
            return self._c.count_documents(scope_filter(self._n, "count", {}))
        scope_filter(self._n, "estimated_count", {})
        return self._c.estimated_document_count(*a, **k)

    def distinct(self, key, *a, **k):
        a, k = self._f("distinct", a, k)
        _AC.saw(self._n)
        return self._c.distinct(key, *a, **k)

    def aggregate(self, pipeline, *a, **k):
        _agg_seen(self._n, pipeline)
        return self._c.aggregate(_pipeline(self._n, list(pipeline)), *a, **k)

    def aggregate_raw_batches(self, pipeline, *a, **k):
        _agg_seen(self._n, pipeline)
        return self._c.aggregate_raw_batches(_pipeline(self._n, list(pipeline)), *a, **k)

    def _w(self, meth: str, a, k, upd: bool):
        a, k = self._f(meth, a, k)
        if upd and len(a) > 1:
            a = (a[0], _upsert_stamp(self._n, a[1], k, a[0]), *a[2:])
        elif upd and "update" in k:
            k = {**k, "update": _upsert_stamp(self._n, k["update"], k, a[0] if a else k.get("filter"))}
        if upd and k.get("upsert"):
            return _AC.wrote(self._n, _retry_upsert(getattr(self._c, meth), a, k))
        return _AC.wrote(self._n, getattr(self._c, meth)(*a, **k))

    def update_one(self, *a, **k):
        return self._w("update_one", a, k, True)

    def update_many(self, *a, **k):
        return self._w("update_many", a, k, True)

    def find_one_and_update(self, *a, **k):
        return self._w("find_one_and_update", a, k, True)

    def find_one_and_delete(self, *a, **k):
        return self._w("find_one_and_delete", a, k, False)

    def delete_one(self, *a, **k):
        return self._w("delete_one", a, k, False)

    def delete_many(self, *a, **k):
        return self._w("delete_many", a, k, False)

    def replace_one(self, flt, doc, *a, **k):
        flt = scope_filter(self._n, "replace_one", flt)
        return _AC.wrote(self._n, self._c.replace_one(flt, stamp(self._n, doc) if k.get("upsert") else doc, *a, **k))

    def find_one_and_replace(self, flt, doc, *a, **k):
        flt = scope_filter(self._n, "find_one_and_replace", flt)
        doc = stamp(self._n, doc) if k.get("upsert") else doc
        return _AC.wrote(self._n, self._c.find_one_and_replace(flt, doc, *a, **k))

    def insert_one(self, doc, *a, **k):
        return _AC.wrote(self._n, self._c.insert_one(stamp(self._n, doc), *a, **k))

    def insert_many(self, docs, *a, **k):
        return _AC.wrote(self._n, self._c.insert_many([stamp(self._n, d) for d in docs], *a, **k))

    def bulk_write(self, requests, *a, **k):
        reqs = list(requests)
        for r in reqs:
            if hasattr(r, "_doc") and not hasattr(r, "_filter"):  # InsertOne
                r._doc = stamp(self._n, r._doc)
                continue
            if hasattr(r, "_filter"):
                r._filter = scope_filter(self._n, f"bulk.{type(r).__name__}", r._filter)
                if getattr(r, "_upsert", False) and hasattr(r, "_doc") and isinstance(r._doc, dict):
                    if any(x.startswith("$") for x in r._doc):
                        r._doc = _upsert_stamp(self._n, r._doc, {"upsert": True}, r._filter)
                    else:
                        r._doc = stamp(self._n, r._doc)
        return _AC.wrote(self._n, self._c.bulk_write(reqs, *a, **k))

    def with_options(self, *a, **k):
        return ScopedCollection(self._c.with_options(*a, **k), self._n)

    def raw(self, reason: str):
        return ScopedCollection(self._c.raw(reason), self._n)


def _agg_seen(name: str, pipeline):
    """An aggregate reads its collection (and $lookup / $unionWith ones); $out / $merge write their target."""
    _AC.saw(name)
    for st in pipeline or []:
        if not isinstance(st, dict):
            continue
        for op in ("$lookup", "$unionWith", "$graphLookup"):
            v = st.get(op)
            if v is not None:
                _AC.saw(v if isinstance(v, str) else v.get("from") or v.get("coll") or "?")
        if "$out" in st or "$merge" in st:
            _AC.saw("?write")  # an answer that writes is never kept; the write moves the version at its end


class TrackedCollection:
    """BKA3d: an unscoped collection as it was (no filter, no stamping), with the answer cache's read note and write
    version bump (services/answer_cache) — every write through the database layer moves the version."""

    __slots__ = ("_c", "_n")
    _READ = ("find", "find_one", "find_raw_batches", "count_documents", "estimated_document_count", "distinct")
    _WRITE = ("insert_one", "insert_many", "update_one", "update_many", "replace_one", "delete_one", "delete_many",
              "find_one_and_update", "find_one_and_replace", "find_one_and_delete", "bulk_write")  # fmt: skip

    def __init__(self, inner, name: str):
        object.__setattr__(self, "_c", inner)
        object.__setattr__(self, "_n", name)

    def __getattr__(self, item):
        f = getattr(self._c, item)
        if item in TrackedCollection._READ:
            _AC.saw(self._n)
            return f
        if item in TrackedCollection._WRITE:
            return lambda *a, **k: _AC.wrote(self._n, f(*a, **k))
        if item in ("aggregate", "aggregate_raw_batches"):
            return lambda pipeline, *a, **k: (_agg_seen(self._n, pipeline), f(pipeline, *a, **k))[1]
        if item == "with_options":
            return lambda *a, **k: TrackedCollection(f(*a, **k), self._n)
        return f

    @property
    def __class__(self):
        return type(self._c)

    def __getitem__(self, item):
        return self._c[item]

    def __eq__(self, other):
        return getattr(other, "_c", other) == self._c

    def __hash__(self):
        return hash(self._n)


def _tracked(c, name):
    return TrackedCollection(c, name) if hasattr(c, "find_one") and hasattr(c, "insert_one") else c


class ScopedDatabase:
    """Thin proxy over a database (or GuardedDatabase): scoped names come back wrapped; the rest pass through."""

    def __init__(self, database):
        object.__setattr__(self, "_db", database)

    def __getattr__(self, item):
        c = getattr(self._db, item)
        return ScopedCollection(c, item) if item in SCOPED else _tracked(c, item)

    def __getitem__(self, item):
        c = self._db[item]
        return ScopedCollection(c, item) if item in SCOPED else _tracked(c, item)

    def get_collection(self, name, *a, **k):
        c = self._db.get_collection(name, *a, **k)
        return ScopedCollection(c, name) if name in SCOPED else _tracked(c, name)

    def unscoped(self):
        """The database under the guard — callers must hold a `platform(reason)` scope (tests / tools only)."""
        return self._db


def wrap(database):
    return database if GUARD == "off" else ScopedDatabase(database)


def observations(limit: int = 500) -> list[dict]:
    rows = [{"collection": k[0], "op": k[1], "kind": k[2], "site": k[3], "where": k[4], "count": v[0],
             "first_at": v[1], "last_at": v[2]} for k, v in OBS.items()]  # fmt: skip
    return sorted(rows, key=lambda r: -r["count"])[:limit]
