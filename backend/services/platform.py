"""MC2 (REQ-1026/1027): the BillPe platform = the home company. Platform-level controls (backups, Back up now,
downloads, storage switch-on, demo reset / reseed, the company lock's switches, Client IP check, platform System
Health, first-launch reset, load-test tools) answer 403 for every other company; the platform console is the
Platform Owner's alone (the home company's bootstrap Owner account)."""

from core import company_scope as cs

PLATFORM_PATHS = (
    "/api/admin/backup",  # /backup, /backup/now, /backup/supabase-now, /backup/dl, /backups…
    "/api/admin/reseed",
    "/api/admin/first-launch",
    "/api/admin/start-fresh",  # MC2-r2: the one-time production start step
    "/api/admin/story-marker",  # MC2-r2: the demo story marker
    "/api/admin/ops",
    "/api/admin/scope",
    "/api/admin/load-test",
    "/api/admin/demo-refresh",
    "/api/admin/docs",  # the product's technical / owner documentation (names KKT's demo accounts)
    "/api/media/buckets",
    "/api/media/switch-on",
    "/api/media/migrate",
    "/api/media/integrity",
    "/api/media/cleanup",
    "/api/metrics",  # MC3 proof find: process-wide request metrics name every company's request paths (ids)
)


def is_platform_company(user: dict | None) -> bool:
    return bool(user) and bool(cs.HOME["id"]) and user.get("company_id") == cs.HOME["id"]


# MC2-r2: permissions whose only use is a platform-level control — never effective outside the home company
# (admin.system_health.view stays: it also opens company-level health — stage / propagation health)
PLATFORM_PERMS = frozenset({"admin.data.backup", "admin.data.reseed", "admin.demo_refresh.run"})


def login_scope(user: dict) -> dict:
    """MC2 Q-197: sign-in history is per company; rows from before MC2 (and unknown-email failures) belong to the home company."""
    cid = user.get("company_id")
    return {"company_id": {"$in": [cid, None]}} if cid == cs.HOME["id"] else {"company_id": cid}


def is_platform_path(path: str) -> bool:
    return path.startswith(PLATFORM_PATHS) or path.startswith("/api/platform")


def is_platform_owner(user: dict | None) -> bool:
    """The home company's bootstrap Owner account (OWNER_BOOTSTRAP_EMAIL) — the only one who opens /platform."""
    from services import first_launch

    email = (first_launch.owner_email() or "").lower()
    return is_platform_company(user) and bool(email) and (user.get("email") or "").lower() == email
