"""Shared by the CLI tools: load backend/.env (no-op when already in the process env) and expose the demo/test credentials.
Secrets are never hardcoded in source — see DEMO_PASSWORD / TEST_PASSWORD in backend/.env."""

import os

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
DEMO_PASSWORD = os.environ["DEMO_PASSWORD"]
TEST_PASSWORD = os.environ.get("TEST_PASSWORD", DEMO_PASSWORD)
PREVIEW_DB = os.environ["DB_NAME"]


def scratch_only(base: str, db: str | None = None) -> None:
    """A3-5 guard: harness / golden probes (which POST, incl. bookings) run ONLY against a scratch copy served on a
    local lab port; the preview API (:8001, the public URL) or the preview DB name aborts the run loudly."""
    from urllib.parse import urlparse

    u = urlparse(base or "")
    lab = u.hostname in ("127.0.0.1", "localhost") and u.port is not None and 8060 <= u.port <= 8069
    if not lab or not (db or "").startswith(("kkt_golden", "kkt_fingold")) or db == PREVIEW_DB:
        raise SystemExit(f"REFUSED: probes may only hit a scratch DB copy on a lab port, not {base!r} / db {db!r}")


def bind_db(name: str | None) -> str:
    """Lab tools with a target database: every in-process app module (db, jobs, session mint, services) must use
    `name`. Call right after parsing the arguments, before any app module is imported. Refuses when the `db`
    module is already bound to another database (the 2026-12-02 incident: jobs + a mint landed on the preview DB)."""
    import sys

    if not name:
        raise SystemExit("REFUSED: no target database")
    m = sys.modules.get("db")
    bound = getattr(getattr(m, "db", None), "name", None)
    if bound and bound != name:
        raise SystemExit(f"REFUSED: app modules are bound to {bound!r}, not the target {name!r}")
    os.environ["DB_NAME"] = name
    return name
