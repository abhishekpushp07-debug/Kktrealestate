import importlib
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import OperationFailure

load_dotenv(Path(__file__).parent / ".env", override=False)  # the platform's env always wins

# Connection pool (Atlas-compatible; all tunable via env, documented in memory/qa/perf/load_report.md):
#   MONGO_MAX_POOL (40)  max sockets per process      MONGO_MIN_POOL (2)   warm sockets kept open
#   MONGO_WAIT_QUEUE_MS (5000) wait for a free socket  MONGO_SST_MS (5000)  server selection timeout
#   MONGO_CONNECT_MS (5000) TCP connect               MONGO_SOCKET_MS (30000) per-operation socket timeout
POOL = {
    "maxPoolSize": int(
        os.environ.get("MONGO_MAX_POOL") or "40"
    ),  # 3I M-10: 4 replicas × 2 workers × 40 ≤ 500 (Atlas shared)
    "minPoolSize": int(os.environ.get("MONGO_MIN_POOL") or "2"),
    "waitQueueTimeoutMS": int(os.environ.get("MONGO_WAIT_QUEUE_MS") or "5000"),
    "serverSelectionTimeoutMS": int(os.environ.get("MONGO_SST_MS") or "5000"),
    "connectTimeoutMS": int(os.environ.get("MONGO_CONNECT_MS") or "5000"),
    "socketTimeoutMS": int(os.environ.get("MONGO_SOCKET_MS") or "30000"),
    "maxIdleTimeMS": 120000,
    "heartbeatFrequencyMS": 10000,
}
client = AsyncIOMotorClient(
    os.environ["MONGO_URL"],
    **POOL,
    retryWrites=True,
    retryReads=True,
    compressors="zlib",
    event_listeners=[__import__("dbtiming").DbTimingListener(), __import__("dbtiming").PoolListener()],
)
__import__("services.txn_ctx", fromlist=["install"]).install()  # 3I REQ-379: open transaction's session auto-attached
_db_raw = client.get_database(
    os.environ["DB_NAME"],
    write_concern=__import__("pymongo").WriteConcern(w="majority", j=True)
    if os.environ.get("MONGO_WRITE_MAJORITY", "1") == "1"
    else None,
)
db = __import__("core.company_scope", fromlist=["wrap"]).wrap(  # MC1: the company guard
    __import__("services.immutable", fromlist=["GuardedDatabase"]).GuardedDatabase(_db_raw)
)  # Phase K: audit_logs / ledger_entries append-only guard
# reads: primary (default) for transactional truth; `db_ro` below for derived read models
# derived read models may be served from secondaries when a replica set exists (standalone ignores the preference)
db_ro = __import__("core.company_scope", fromlist=["wrap"]).wrap(
    client.get_database(os.environ["DB_NAME"], read_preference=__import__("pymongo").ReadPreference.SECONDARY_PREFERRED)
)

MASTER_COLLECTIONS = [
    "room_types",
    "area_types",
    "flat_types",
    "block_types",
    "amenities",
    "milestone_templates",
    "charge_types",
    "payment_modes",
    "bank_accounts",
    "document_types",
    "floor_plan_templates",
    "plc_types",
    "spec_categories",
    "spec_items",
]


_IX_OPTS = ("unique", "partialFilterExpression", "sparse", "expireAfterSeconds")


async def _same_key_exists(coll, keys, opts: dict | None = None) -> bool:
    """An index with this exact key spec AND options already exists under another name (older ad-hoc index) — equivalent, nothing to do."""
    want = [
        (k, v)
        for k, v in (keys.items() if isinstance(keys, dict) else ([(keys, 1)] if isinstance(keys, str) else list(keys)))
    ]
    want_opts = {o: (opts or {}).get(o) for o in _IX_OPTS if (opts or {}).get(o) not in (None, False)}
    try:
        info = await coll.index_information()
    except Exception:  # noqa: BLE001
        return False
    return any(
        [(k, v) for k, v in ix["key"]] == want
        and {o: ix.get(o) for o in _IX_OPTS if ix.get(o) not in (None, False)} == want_opts
        for ix in info.values()
    )


async def _ci(coll, *args, **kwargs):
    """Idempotent index creation: an equivalent index under another name is recognised by key; any other conflict is logged, never fatal."""
    if args and await _same_key_exists(coll, args[0], kwargs):
        return
    try:
        await coll.create_index(*args, **kwargs)
    except OperationFailure as e:
        logging.getLogger("kkt.db").warning("index %s.%s skipped: %s", coll.name, args[0], str(e)[:120])


async def _indexes_auth():
    """users, refresh tokens (TTL mirror), roles."""
    await _ci(db.users, "email", unique=True)
    await _ci(db.users, "id", unique=True)
    await _ci(db.refresh_tokens, "token_hash", unique=True)
    await _ci(db.refresh_tokens, "user_id")
    await _ci(
        db.refresh_tokens, "expires_dt", expireAfterSeconds=0, name="ttl_expires_dt"
    )  # Date mirror of ISO expires_at
    await _ci(db.portal_refresh_tokens, "expires_dt", expireAfterSeconds=0, name="ttl_expires_dt")
    await _ci(db.roles, "id", unique=True)
    await _ci(db.roles, [("company_id", ASCENDING), ("name", ASCENDING)])
    # B3: company code unique platform-wide; a PIN phone unique per company; one pending request per company + phone
    await _ci(db.companies, "company_code", unique=True, name="uniq_company_code",
              partialFilterExpression={"company_code": {"$type": "string"}})  # fmt: skip
    await _ci(db.users, [("company_id", ASCENDING), ("pin_phone", ASCENDING)], unique=True, name="uniq_company_pin_phone",
              partialFilterExpression={"pin_phone": {"$type": "string"}})  # fmt: skip
    await _ci(db.owner_app_links, "id", unique=True)  # OA1: hashes only (REQ-1139)
    await _ci(db.owner_app_links, [("company_id", ASCENDING), ("key_hash", ASCENDING)], unique=True,
              partialFilterExpression={"key_hash": {"$type": "string"}})  # fmt: skip
    await _ci(db.owner_app_links, [("company_id", ASCENDING), ("poll_hash", ASCENDING)], unique=True)
    await _ci(db.owner_app_links, [("company_id", ASCENDING), ("user_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.owner_app_idempotency, [("company_id", ASCENDING), ("link_id", ASCENDING), ("key", ASCENDING)],
              unique=True)  # fmt: skip
    await _ci(db.owner_app_idempotency, "created_at", expireAfterSeconds=24 * 3600, name="ttl_created_at")  # BKA3a
    await _ci(db.staff_requests, "id", unique=True)
    await _ci(db.staff_requests, [("company_id", ASCENDING), ("phone", ASCENDING)], unique=True,
              name="uniq_pending_staff_request", partialFilterExpression={"status": "pending"})  # fmt: skip
    await _ci(db.staff_requests, [("company_id", ASCENDING), ("status", ASCENDING), ("created_at", DESCENDING)])


async def _indexes_masters_inventory():
    """masters, projects/blocks/flats, bookings, customers, demands, payments, ledger, files, locks, cache."""
    for c in MASTER_COLLECTIONS:
        await db[c].create_index("id", unique=True)
        await db[c].create_index([("company_id", ASCENDING), ("is_active", ASCENDING), ("name", ASCENDING)])
    await _ci(db.projects, "id", unique=True)
    await _ci(db.projects, [("company_id", ASCENDING), ("code", ASCENDING)], unique=True)
    await _ci(db.blocks, "id", unique=True)
    await _ci(db.blocks, [("project_id", ASCENDING), ("code", ASCENDING)], unique=True)
    await _ci(db.flats, "id", unique=True)
    await _ci(db.flats, [("block_id", ASCENDING), ("flat_number", ASCENDING)], unique=True)
    await _ci(db.flats, [("project_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.flats, [("block_id", ASCENDING), ("floor", ASCENDING), ("position", ASCENDING)])
    await _ci(
        db.audit_logs,
        [("entity_type", ASCENDING), ("entity_id", ASCENDING), ("created_at", DESCENDING)],
        name="audit_entity_created",
    )
    await _ci(db.audit_logs, [("created_at", DESCENDING)])
    await _ci(db.audit_logs, "actor_id")
    await _ci(db.companies, "id", unique=True)
    await _ci(db.idempotency_keys, [("user_id", ASCENDING), ("key", ASCENDING)], unique=True)
    await _ci(db.idempotency_keys, "created_at", expireAfterSeconds=86400)
    await _ci(db.idempotency_claims, [("owner", ASCENDING), ("key", ASCENDING)], unique=True, name="uniq_idem_claim")
    await _ci(db.idempotency_claims, "created_at", expireAfterSeconds=86400, name="ttl_idem_claims")
    await _ci(
        db.files,
        [("company_id", ASCENDING), ("entity_type", ASCENDING), ("entity_id", ASCENDING), ("created_at", DESCENDING)],
    )
    await _ci(db.flats, [("block_id", ASCENDING), ("display_state", ASCENDING)])
    await _ci(db.flats, [("block_id", ASCENDING), ("allocation_category_code", ASCENDING)])
    await _ci(db.flats, [("status", ASCENDING), ("hold.expires_at", ASCENDING)])
    await _ci(db.allocation_categories, [("company_id", ASCENDING), ("code", ASCENDING)], unique=True)
    await _ci(db.hold_reasons, [("company_id", ASCENDING), ("code", ASCENDING)], unique=True)
    await _ci(db.files, [("project_id", ASCENDING), ("is_active", ASCENDING)])
    await _ci(db.uploads, "file_id")
    await _ci(db.uploads, "created_at", expireAfterSeconds=172800)
    await _ci(db.rate_limits, [("bucket", ASCENDING), ("slot", ASCENDING)], unique=True)
    await _ci(db.rate_limits, "expires_at", expireAfterSeconds=0)
    await _ci(db.login_events, [("created_at", DESCENDING)])
    # 5S S7 (REQ-687): telemetry carries a Date and expires; legal and audit rows never do. Older rows without ttl_dt stay.
    await _ci(db.login_events, "ttl_dt", expireAfterSeconds=90 * 86400, name="ttl_login_events")
    await _ci(db.job_runs, "ttl_dt", expireAfterSeconds=30 * 86400, name="ttl_job_runs")
    await _ci(db.notifications, "ttl_dt", expireAfterSeconds=90 * 86400, name="ttl_notifications")
    await _ci(
        db.login_events, [("email", ASCENDING), ("ip", ASCENDING), ("success", ASCENDING), ("created_at", DESCENDING)]
    )


async def _indexes_list_sorts():
    """Phase J2 keyset indexes for every allowed list sort + read-path indexes."""
    # Phase J2: compound keyset indexes (company, sort_key, id) for every allowed list sort + read-path indexes proven
    # on kkt_scale (tools/explain_audit.py → 0 COLLSCAN / 0 in-memory sort)
    LIST_SORTS = importlib.import_module(
        "tools.explain_audit"
    ).LIST_SORTS  # lazy: tools/ is a script package, not an app layer
    for coll, keys in LIST_SORTS.items():
        for k in keys:
            spec = ([("company_id", ASCENDING)] if coll != "audit_logs" else []) + [(k, ASCENDING), ("id", ASCENDING)]
            await _safe_index(db[coll], spec, f"ks_company_{k}_id")
        if coll != "audit_logs":
            await _safe_index(
                db[coll],
                [("company_id", ASCENDING), ("project_id", ASCENDING), (keys[0], DESCENDING), ("id", DESCENDING)],
                f"ks_project_{keys[0]}_id",
            )
    for coll, spec, name in [
        ("customers", [("company_id", ASCENDING), ("is_active", ASCENDING), ("full_name", ASCENDING)], "search_name"),
        ("bookings", [("company_id", ASCENDING), ("booking_number", ASCENDING)], "search_booking_number"),
        ("bookings", [("customer_id", ASCENDING), ("booking_date", DESCENDING)], "c360_bookings"),
        (
            "bookings",
            [("company_id", ASCENDING), ("status", ASCENDING), ("project_id", ASCENDING)],
            "active_by_project",
        ),
        (
            "bookings",
            [("project_id", ASCENDING), ("status", ASCENDING), ("block_id", ASCENDING)],
            "project_block_summary",
        ),
        (
            "bookings",
            [("project_id", ASCENDING), ("status", ASCENDING), ("booking_date", DESCENDING)],
            "tower_sales_pace",
        ),
        (
            "bookings",
            [("company_id", ASCENDING), ("other_charges.demand_history.due_on", ASCENDING)],
            "oc_parts_due_on",
        ),
        ("payments", [("booking_id", ASCENDING), ("payment_date", DESCENDING)], "booking_payments"),
        ("payments", [("company_id", ASCENDING), ("status", ASCENDING), ("payment_date", ASCENDING)], "status_date"),
        (
            "payments",
            [("company_id", ASCENDING), ("status", ASCENDING), ("project_id", ASCENDING), ("payment_date", ASCENDING)],
            "status_project_date",
        ),
        (
            "demands",
            [("booking_id", ASCENDING), ("voided", ASCENDING), ("installment_seq", ASCENDING)],
            "booking_installments",
        ),
        (
            "demands",
            [("company_id", ASCENDING), ("voided", ASCENDING), ("status", ASCENDING), ("due_date", ASCENDING)],
            "overdue",
        ),
        (
            "audit_logs",
            [("entity_type", ASCENDING), ("entity_id", ASCENDING), ("created_at", DESCENDING)],
            "entity_time",
        ),
        (
            "flats",
            [("block_id", ASCENDING), ("is_active", ASCENDING), ("floor", ASCENDING), ("position", ASCENDING)],
            "block_grid",
        ),
        ("flats", [("project_id", ASCENDING), ("is_active", ASCENDING), ("status", ASCENDING)], "project_status"),
        ("leads", [("company_id", ASCENDING), ("is_active", ASCENDING), ("status", ASCENDING)], "pipeline"),
    ]:
        await _safe_index(db[coll], spec, name)


async def _indexes_catalogues():
    """catalogue collections."""
    for c in ("floor_plan_templates", "plc_types", "spec_categories", "spec_items", "rate_cards", "parking_slots"):
        await db[c].create_index("id", unique=True)
    await _ci(db.rate_cards, [("project_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.parking_slots, [("project_id", ASCENDING), ("number", ASCENDING)], unique=True)
    await _ci(db.parking_slots, [("project_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.projects, [("name", "text"), ("code", "text"), ("address.city", "text")])
    await _ci(db.blocks, [("name", "text"), ("code", "text")])
    await _ci(db.flats, [("flat_number", "text")])
    await _ci(db.flats, "flat_number")
    await _ci(db.users, [("name", "text"), ("email", "text")])


async def _indexes_business_compound():
    """per-company compound indexes for business collections + payment_plans migration."""
    for c in ("customers", "leads", "bookings", "payments", "demands", "documents", "ledger_entries", "contra_entries"):
        await db[c].create_index("id", unique=True)
    await _ci(db.customers, [("company_id", ASCENDING), ("phone", ASCENDING)])
    await _ci(
        db.customers,
        [("company_id", ASCENDING), ("phone", ASCENDING)],
        unique=True,
        name="uniq_active_phone",
        partialFilterExpression={"is_active": True},
    )
    await _ci(db.customers, "pan_hash")
    await _ci(db.customers, [("full_name", "text"), ("phone", "text"), ("customer_code", "text")])
    await _ci(db.leads, [("company_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.leads, "next_follow_up_at")
    await _ci(db.bookings, [("project_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.bookings, [("block_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.bookings, "customer_id")
    await _ci(db.bookings, "flat_id")
    await _ci(db.payments, [("booking_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.payments, [("company_id", ASCENDING), ("payment_date", DESCENDING)])
    await _ci(db.payments, [("project_id", ASCENDING), ("payment_date", DESCENDING)])
    await _ci(
        db.payments,
        [("company_id", ASCENDING), ("status", ASCENDING), ("amount_paise", ASCENDING)],
        name="payments_totals_covered",
    )
    await _ci(
        db.payments,
        [
            ("company_id", ASCENDING),
            ("payment_category", ASCENDING),
            ("status", ASCENDING),
            ("amount_paise", ASCENDING),
        ],
        name="payments_totals_by_category",
    )
    await _ci(db.demands, [("booking_id", ASCENDING), ("posted_at", ASCENDING)])
    await _ci(db.demands, [("block_id", ASCENDING), ("milestone_seq", ASCENDING)])
    # 3IR REQ-437: the duplicate-installment guard applies to int AND long (was int only); old filter replaced once
    seq_filter = {"voided": False, "installment_seq": {"$type": ["int", "long"]}}
    for name, ix in (await db.demands.index_information()).items():
        if [k for k, _ in ix["key"]] == ["booking_id", "installment_seq"] and ix.get(
            "partialFilterExpression"
        ) != seq_filter:
            await db.demands.drop_index(name)
    await _ci(
        db.demands,
        [("booking_id", ASCENDING), ("installment_seq", ASCENDING)],
        unique=True,
        partialFilterExpression=seq_filter,
    )
    await _ci(
        db.payment_plan_assignments, [("project_id", ASCENDING), ("block_id", ASCENDING), ("is_active", ASCENDING)]
    )
    try:
        await db.payment_plans.drop_index("name_1")  # Phase M: names are unique per project+tower, not globally
    except Exception:
        logging.getLogger(__name__).debug("ignored non-fatal error", exc_info=True)
    await _ci(
        db.payment_plans,
        [("company_id", ASCENDING), ("project_id", ASCENDING), ("block_id", ASCENDING), ("name", ASCENDING)],
        unique=True,
        name="plan_name_scope",
        partialFilterExpression={"is_active": True},
    )
    # ledger_entries (booking_id, seq): unique, created by services.invariants (3G) — duplicates never stop startup
    await _ci(db.notifications, [("user_id", ASCENDING), ("read", ASCENDING), ("created_at", DESCENDING)])
    await _ci(db.notifications, [("audit_id", ASCENDING), ("user_id", ASCENDING)])
    await _ci(db.notifications, [("swept_v", ASCENDING), ("user_id", ASCENDING)])
    await _ci(db.audit_logs, [("propagated_complete", ASCENDING), ("created_at", ASCENDING)])
    # REQ-211: every write marks its own outbox row by id, and the after-commit snapshot looks up the context's previous row
    await _ci(db.audit_logs, "id")
    await _ci(db.payments, [("company_id", ASCENDING), ("status", ASCENDING), ("posted_at", ASCENDING)])
    await _ci(db.payments, [("company_id", ASCENDING), ("status", ASCENDING), ("reversal.at", ASCENDING)])
    await _ci(db.audit_logs, [("snapshot_ctx.booking_id", ASCENDING), ("created_at", DESCENDING)])
    # 3I: flat / project context "before" lookup scanned every company audit row (2.2 s on preview) without these
    await _ci(db.audit_logs, [("snapshot_ctx.flat_id", ASCENDING), ("created_at", DESCENDING)])
    await _ci(db.audit_logs, [("snapshot_ctx.project_id", ASCENDING), ("created_at", DESCENDING)])
    for coll in (db.audit_logs, db.audit_logs_archive):  # B2 Global history: additive, cursor order + filters
        await _ci(
            coll, [("company_id", ASCENDING), ("created_at", DESCENDING), ("id", DESCENDING)], name="hist_cid_at_id"
        )
        await _ci(coll, [("actor_id", ASCENDING), ("created_at", DESCENDING)], name="hist_actor_at")
        await _ci(coll, [("module_name", ASCENDING), ("created_at", DESCENDING)], name="hist_module_at")
        await _ci(coll, "record_label", name="hist_record_label")
    for k in ("snapshot_ctx.booking_id", "snapshot_ctx.flat_id"):
        await _ci(db.audit_logs_archive, [(k, ASCENDING), ("created_at", DESCENDING)])
    await _ci(db.history_exports, "id", unique=True)
    await _ci(db.history_export_chunks, [("export_id", ASCENDING), ("n", ASCENDING)])
    await _ci(db.refunds, [("booking_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.refunds, [("company_id", ASCENDING), ("paid_date", ASCENDING)])
    await _ci(db.demands, [("company_id", ASCENDING), ("status", ASCENDING), ("due_date", ASCENDING)])
    await _ci(db.leads, [("company_id", ASCENDING), ("source", ASCENDING), ("is_read", ASCENDING)])
    await _ci(db.backups, "expires_at", expireAfterSeconds=86400)
    await _ci(db.report_presets, [("user_id", ASCENDING), ("report_key", ASCENDING)])
    await _ci(db.documents, [("entity_type", ASCENDING), ("entity_id", ASCENDING)])
    await _ci(db.user_home_layouts, [("user_id", ASCENDING), ("company_id", ASCENDING)], unique=True)
    await _ci(db.contra_entries, "date")


async def _indexes_phase11a():
    """Phase 11A canonical additions + ESR-aligned compound indexes."""
    # ---- Phase 11A: canonical additions + ESR-aligned compound indexes for every list/search path ----
    await _ci(db.catalogue_items, "id", unique=True)
    await _ci(db.catalogue_items, [("company_id", ASCENDING), ("type", ASCENDING), ("code", ASCENDING)], unique=True)
    await _ci(
        db.catalogue_items,
        [("company_id", ASCENDING), ("type", ASCENDING), ("is_active", ASCENDING), ("sort_order", ASCENDING)],
    )
    await _ci(db.communications, "id", unique=True)
    await _ci(db.communications, [("company_id", ASCENDING), ("customer_id", ASCENDING), ("happened_at", DESCENDING)])
    await _ci(db.communications, [("company_id", ASCENDING), ("lead_id", ASCENDING), ("happened_at", DESCENDING)])
    await _ci(db.project_summaries, "project_id", unique=True)
    await _ci(db.project_summaries, [("company_id", ASCENDING), ("project_id", ASCENDING)])
    await _ci(db.block_summaries, "block_id", unique=True)
    await _ci(db.block_summaries, "project_id")
    await _ci(db.customer_summaries, "customer_id", unique=True)
    await _ci(db.customer_summaries, [("company_id", ASCENDING), ("engagement_score", DESCENDING)])
    await _ci(db.dashboard_snapshots, [("company_id", ASCENDING), ("scope_hash", ASCENDING)], unique=True)
    await _ci(db.cache, "expires_at", expireAfterSeconds=0)
    await _ci(db.locks, "name", unique=True)
    await _ci(db.report_cache, "expires_at", expireAfterSeconds=0)
    # list paths: (company, filter, sort)
    await _ci(
        db.customers,
        [("company_id", ASCENDING), ("is_active", ASCENDING), ("created_at", DESCENDING), ("id", ASCENDING)],
    )
    await _ci(
        db.customers, [("company_id", ASCENDING), ("lifecycle_stage", ASCENDING), ("engagement_score", DESCENDING)]
    )
    await _ci(
        db.customers,
        [("company_id", ASCENDING), ("assigned_sales_user_id", ASCENDING), ("next_follow_up_at", ASCENDING)],
    )
    await _ci(
        db.bookings, [("company_id", ASCENDING), ("status", ASCENDING), ("booking_date", DESCENDING), ("id", ASCENDING)]
    )
    await _ci(db.bookings, [("company_id", ASCENDING), ("customer_id", ASCENDING), ("booking_date", DESCENDING)])
    await _ci(
        db.bookings,
        [("company_id", ASCENDING), ("project_id", ASCENDING), ("status", ASCENDING), ("booking_date", DESCENDING)],
    )
    await _ci(db.bookings, "customer_name")
    await _ci(
        db.payments, [("company_id", ASCENDING), ("status", ASCENDING), ("payment_date", DESCENDING), ("id", ASCENDING)]
    )
    await _ci(
        db.payments,
        [("booking_id", ASCENDING), ("against", ASCENDING), ("payment_category", ASCENDING), ("status", ASCENDING)],
    )
    await _ci(db.payments, "customer_id")
    await _ci(
        db.payments,
        [("company_id", ASCENDING), ("status", ASCENDING), ("payment_mode_code", ASCENDING)],
        partialFilterExpression={"status": "Pending"},
    )
    await _ci(db.demands, [("customer_id", ASCENDING), ("status", ASCENDING), ("due_date", ASCENDING)])
    await _ci(
        db.demands,
        [("project_id", ASCENDING), ("status", ASCENDING), ("due_date", ASCENDING)],
        partialFilterExpression={"status": {"$in": ["Open", "Partially Paid"]}},
    )
    await _ci(
        db.leads, [("company_id", ASCENDING), ("status", ASCENDING), ("created_at", DESCENDING), ("id", ASCENDING)]
    )
    await _ci(db.leads, [("company_id", ASCENDING), ("project_id", ASCENDING), ("status", ASCENDING)])
    await _ci(db.leads, [("company_id", ASCENDING), ("phone", ASCENDING)])
    await _ci(db.leads, [("company_id", ASCENDING), ("assigned_to", ASCENDING), ("next_follow_up_at", ASCENDING)])
    await _ci(db.flats, [("company_id", ASCENDING), ("status", ASCENDING), ("project_id", ASCENDING)])
    await _ci(db.site_visits, [("company_id", ASCENDING), ("date", ASCENDING), ("slot_start", ASCENDING)])
    await _ci(db.site_visits, [("project_id", ASCENDING), ("date", ASCENDING), ("status", ASCENDING)])
    await _ci(db.site_visits, [("lead_id", ASCENDING), ("status", ASCENDING), ("date", ASCENDING)])
    await _ci(db.service_requests, [("company_id", ASCENDING), ("status", ASCENDING), ("created_at", DESCENDING)])
    await _ci(db.service_requests, [("customer_id", ASCENDING), ("created_at", DESCENDING)])
    await _ci(db.notifications, [("user_id", ASCENDING), ("withdrawn", ASCENDING), ("read", ASCENDING)])
    await _ci(db.ledger_entries, [("booking_id", ASCENDING), ("ref", ASCENDING)])
    await _ci(db.brochure_downloads, [("lead_id", ASCENDING), ("at", DESCENDING)])
    await _ci(db.brochure_downloads, [("project_id", ASCENDING), ("at", DESCENDING)])
    await _ci(db.login_events, [("account_id", ASCENDING), ("success", ASCENDING), ("created_at", DESCENDING)])
    await _ci(db.portal_accounts, "customer_id")
    await _ci(db.audit_logs, [("company_id", ASCENDING), ("created_at", DESCENDING)])


# 3IR REQ-433: strict prefix duplicates of a longer index on the same collection, 0 (or near-0) accesses on preview;
# every query they could serve is served by the longer index. Dropped here, never re-created.
REDUNDANT_INDEXES = (
    ("audit_logs", "entity_type_1_entity_id_1"),  # ⊂ audit_entity_created
    ("customers", "company_id_1_full_name_1"),  # ⊂ ks_company_full_name_id
    ("login_events", "email_1"),  # ⊂ email_1_ip_1_success_1_created_at_-1
)


async def drop_redundant_indexes():
    for coll, name in REDUNDANT_INDEXES:
        try:
            if name in await db[coll].index_information():
                await db[coll].drop_index(name)
        except Exception:  # noqa: BLE001 — never fatal at start-up
            logging.getLogger(__name__).warning("could not drop redundant index %s.%s", coll, name, exc_info=True)


async def ensure_indexes():
    """Idempotent index set, one helper per collection group (CR-2 C9). Guarded by tests/test_index_snapshot.py."""
    await _indexes_auth()
    await _indexes_masters_inventory()
    await _indexes_list_sorts()
    await _indexes_catalogues()
    await _indexes_business_compound()
    await _indexes_phase11a()
    await _indexes_phase3i()
    await _ci(db.jewel_assignments, [("company_id", ASCENDING), ("kind", ASCENDING), ("ref_id", ASCENDING)], name="company_kind_ref",
              unique=True)  # fmt: skip
    await _safe_index(
        db.powerful_views,
        [("company_id", ASCENDING), ("user_id", ASCENDING), ("report", ASCENDING)],
        "company_user_report",
    )
    await drop_redundant_indexes()
    # MC1c: number series (counters, booking / receipt / demand … numbers, stage names, setting keys) unique per company
    await importlib.import_module("services.company_indexes").ensure()


async def _indexes_phase3i():
    """3I (M-04): the three collection scans the 3G audit found."""
    await _safe_index(db.job_runs, [("job", ASCENDING), ("started_at", DESCENDING)], "job_started")
    await _safe_index(db.doc_verifications, [("code", ASCENDING)], "code")
    await _safe_index(db.generated_documents, [("booking_id", ASCENDING), ("type", ASCENDING)], "booking_type")
    await _safe_index(db.ledger_entries, [("type", ASCENDING), ("date", ASCENDING)], "type_date")  # refunds in a period
    await _safe_index(  # 3I: Payment behaviour reads the paid-to-date running totals from the index alone
        db.ledger_entries,
        [
            ("booking_id", ASCENDING),
            ("seq", ASCENDING),
            ("date", ASCENDING),
            ("cash_paid_cum_paise", ASCENDING),
            ("account_paid_cum_paise", ASCENDING),
        ],
        "paid_cum_covered",
    )
    await _safe_index(  # plan-change history for the bookings shown (Transfers report)
        db.audit_logs,
        [("company_id", ASCENDING), ("action", ASCENDING), ("entity_id", ASCENDING)],
        "company_action_entity",
    )
    await _safe_index(db.letter_queue, [("done_at", ASCENDING), ("created_at", ASCENDING)], "undone_letters")  # M-09
    # received = cleared: the cheque / DD branch of definitions.received_match ranges on cleared_at (was a full scan)
    for name, day in (("received_mode_day", "payment_date"), ("received_instrument", "cleared_at")):
        await _safe_index(
            db.payments,
            [("company_id", ASCENDING), ("status", ASCENDING), ("payment_mode_code", ASCENDING), (day, ASCENDING)],
            name,
        )


async def _safe_index(coll, spec, name):
    """Idempotent: ignores 'already exists with a different name' (older ad-hoc indexes) so startup never fails on index drift."""
    if await _same_key_exists(coll, spec):
        return
    try:
        await coll.create_index(spec, name=name, background=True)
    except Exception as e:  # noqa: BLE001
        logging.getLogger("db").info("index %s.%s skipped: %s", coll.name, name, str(e)[:80])
