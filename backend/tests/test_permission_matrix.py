"""Permission matrix: derived from the FastAPI dependency graph (require(<perm>) / portal_user / public prefix) and asserted at runtime.

Rules: /api/public/* and /api/health|ready → open; /api/portal/* → portal token only (ERP tokens rejected);
everything else → 401 anonymous, 401/403 for a portal token, 403 for roles missing the permission, and never a 5xx."""

import os
import sys
import time
from pathlib import Path

import pytest
import requests

TEST_PASSWORD = os.environ["TEST_PASSWORD"]  # seeded-user password from backend/.env (loaded by conftest)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

OPEN_EXACT = {
    "/api/owner-app/v1/link",  # OA1: the link request and its poll (company code + phone + PIN, then the poll secret)
    "/api/owner-app/v1/unlink",  # OA1: these three take the device key, checked in code (routers/owner_app.device)
    "/api/owner-app/v1/lock-state",
    "/api/owner-app/v1/me",
    "/api/owner-app/v1/catalog",  # OA2: device key checked in code too; health is public (ok, time, version only)
    "/api/owner-app/v1/reports/{id}",
    "/api/owner-app/v1/reports/{id}/drill",  # OA-DR: device key checked in code (reader → device)
    "/api/owner-app/v1/books/kinds",  # OA-BK: device key checked in code (reader → device)
    "/api/owner-app/v1/books",
    "/api/owner-app/v1/books/{id}",
    "/api/owner-app/v1/books/{id}/file",
    "/api/owner-app/v1/unlock",
    "/api/owner-app/v1/panic",  # EL1: device key checked in code too
    "/api/owner-app/v1/health",
    "/api/owner-app/v1/sales/projects",  # BKA1a: device key checked in code (reader → device), then the website's own require
    "/api/owner-app/v1/sales/projects/{project_id}/towers",
    "/api/owner-app/v1/sales/towers/{block_id}/grid",
    "/api/owner-app/v1/sales/flats/{flat_id}/card",
    "/api/owner-app/v1/sales/flats/{flat_id}/present",  # BKA1b: the same (reader → device, then the website's require)
    "/api/owner-app/v1/sales/flats/{flat_id}/present/cost-sheet",
    "/api/owner-app/v1/sales/flats/{flat_id}/price",
    "/api/owner-app/v1/sales/bookings/breakdown-preview",
    "/api/owner-app/v1/sales/flats/{flat_id}/plans",
    "/api/owner-app/v1/sales/bookings",  # BKA3c: reader / writer → device, then the website's own require
    "/api/owner-app/v1/sales/settings/bookings",
    "/api/owner-app/v1/sales/parking",
    "/api/owner-app/v1/sales/sales-users",
    "/api/owner-app/v1/sales/parking/{slot_id}/attach",
    "/api/owner-app/v1/sales/parking/{slot_id}/detach",
    "/api/owner-app/v1/sales/bookings/{booking_id}",  # BKA3d: reader → device, then the website route's own require
    "/api/owner-app/v1/sales/bookings/{booking_id}/demands",
    "/api/owner-app/v1/sales/bookings/{booking_id}/actions",
    "/api/owner-app/v1/sales/bookings/{booking_id}/plan-timeline",
    "/api/owner-app/v1/sales/bookings/{booking_id}/ledger",
    "/api/owner-app/v1/sales/bookings/{booking_id}/cash-band",
    "/api/owner-app/v1/sales/bookings/{booking_id}/bundle",
    "/api/owner-app/v1/sales/bookings/{booking_id}/cancellation-preview",
    "/api/owner-app/v1/sales/bookings/{booking_id}/refunds",
    "/api/owner-app/v1/sales/payments",  # BKA5a: device key checked in code (reader / writer → device), then the website's require
    "/api/owner-app/v1/sales/payments/summary",
    "/api/owner-app/v1/sales/payments/demands",
    "/api/owner-app/v1/sales/payments/cheques-in-hand",
    "/api/owner-app/v1/sales/payments/{payment_id}",
    "/api/owner-app/v1/sales/payments/allocation-preview",
    "/api/owner-app/v1/sales/payment-modes",
    "/api/owner-app/v1/sales/bank-accounts",
    "/api/owner-app/v1/sales/payments/{payment_id}/clear",
    "/api/owner-app/v1/sales/payments/{payment_id}/bounce",
    "/api/owner-app/v1/sales/payments/{payment_id}/reverse",
    "/api/owner-app/v1/sales/documents/request",  # BKA5b: device key in code (reader / writer), then the website's right
    "/api/owner-app/v1/sales/documents/file/{fid}",
    "/api/owner-app/v1/sales/documents/register",
    "/api/owner-app/v1/sales/documents/{doc_id}/share",
    "/api/owner-app/v1/sales/hold-reasons",  # BKA3b: reader / writer → device, then the website's own require
    "/api/owner-app/v1/sales/flats/{flat_id}/hold",
    "/api/owner-app/v1/sales/flats/{flat_id}/release",
    "/api/owner-app/v1/sales/flats/{flat_id}/undo",
    "/api/owner-app/v1/sales/customers",  # BKA3a: reader / writer → device, then the website's own require
    "/api/owner-app/v1/sales/customers/check-duplicate",
    "/api/owner-app/v1/sales/customers/{customer_id}",
    "/api/owner-app/v1/sales/customers/{customer_id}/kyc/upload-url",
    "/api/owner-app/v1/sales/customers/{customer_id}/kyc/uploads",
    "/api/owner-app/v1/sales/customers/{customer_id}/kyc/uploads/{upload_id}/confirm",
    "/api/owner-app/v1/sales/customers/{customer_id}/kyc/uploads/{upload_id}/parts/{n}",
    "/api/owner-app/v1/sales/customers/{customer_id}/kyc/uploads/{upload_id}/complete",
    "/api/owner-app/v1/sales/bookings/{booking_id}/cancellation-preview",  # BKA-LIFE L1: reader/writer → device, then the website's require
    "/api/owner-app/v1/sales/bookings/{booking_id}/agreement",
    "/api/owner-app/v1/sales/bookings/{booking_id}/cancel",
    "/api/owner-app/v1/sales/bookings/{booking_id}/agreement-signed",
    "/api/owner-app/v1/sales/bookings/{booking_id}/agreement-signed/correct",
    "/api/owner-app/v1/sales/bookings/{booking_id}/other-charges/demand",
    "/api/owner-app/v1/sales/waivers",  # BKA-LIFE L2: reader/writer → device, then the website's require
    "/api/owner-app/v1/sales/waivers/{waiver_id}/approve",
    "/api/owner-app/v1/sales/waivers/{waiver_id}/reject",
    "/api/owner-app/v1/sales/waivers/{waiver_id}/cancel",
    "/api/owner-app/v1/sales/waiver-register",
    "/api/owner-app/v1/sales/bookings/{booking_id}/transfer",  # BKA-LIFE L3
    "/api/owner-app/v1/sales/bookings/{booking_id}/swap",
    "/api/owner-app/v1/sales/bookings/{booking_id}/complete",
    "/api/owner-app/v1/sales/refunds",
    "/api/owner-app/v1/sales/refunds/{refund_id}/pay",
    "/api/health",
    "/api/health/host-proof",
    "/api/ready",
    "/api/messaging/webhooks/resend",
    "/api/auth/login",
    "/api/auth/login-options",
    "/api/auth/login/mfa",
    "/api/auth/refresh",
    "/api/auth/logout",
    "/api/openapi.json",
    "/api/portal/auth/login",
    "/api/portal/auth/refresh",
    "/api/portal/config",
    "/api/admin/backups/{backup_id}/download",
    "/api/exports/{export_id}/download",
    "/api/files/{file_id}/download",
    "/api/admin/backup/dl/{rid}",  # 3V-A: signed 15-min backup download
    "/api/files/variants/{name}",
    "/api/media/v/{file_id}/{name}",
    "/api/photos/{photo_id}/img",
    "/api/universal/books/{book_id}/dl",
    "/api/docgen/shared/{token}",
    "/api/auth/staff/company",  # B3: public staff sign-up / sign-in (rate-limited like /auth/login)
    "/api/auth/staff/request",
    "/api/auth/staff/login",
    "/api/auth/staff/first-pin",  # carries its own short pin_change token
    "/api/signup/meta",  # MC2: public company sign-up (off unless COMPANY_SIGNUP_ENABLED) + Owner reset by email
    "/api/signup/code",
    "/api/signup/start",
    "/api/signup/verify",
    "/api/signup/owner-reset",
    "/api/signup/owner-reset/confirm",
}  # signed-token download links (15 min)
ALWAYS_SKIP = (
    "/api/admin/reseed",
    "/api/admin/backup",
    "/api/admin/ops/offsite-copy",
    "/api/admin/docs/regenerate",
    "/api/admin/integrity/repair",
)


def _route_perms():
    """Walk the app's routes and read the permission each `require()` dependency closes over."""
    from server import app

    out = {}
    for r in app.routes:
        path = getattr(r, "path", "")
        if not path.startswith("/api") or not getattr(r, "methods", None) or not hasattr(r, "dependant"):
            continue
        perms, portal, authed = set(), False, False
        for dep in r.dependant.dependencies:
            fn = dep.call
            name = getattr(fn, "__name__", "")
            if name == "dep" and fn.__closure__:
                for c in fn.__closure__:
                    if isinstance(c.cell_contents, str):
                        perms.add(c.cell_contents)
                    elif isinstance(c.cell_contents, (list, tuple, set, frozenset)) and all(
                        isinstance(x, str) for x in c.cell_contents
                    ):
                        perms.update(c.cell_contents)
                authed = True
            elif name in ("portal_user", "portal_booking", "portal_account"):
                portal = True
            elif name in (
                "get_current_user",
                "require_super_admin",
                "owner_or_super_admin",
                "access_claims",
                "launch_reset_owner",
            ):  # EL2: token
                authed = True
                if name == "owner_or_super_admin":  # B3 special power, checked in code, never a grantable code
                    perms.add("<owner-or-super-admin>")
                if name == "launch_reset_owner":  # LR1: the company Owner only, checked in code; everyone else 403
                    perms.add("<owner-only>")
            for sub in dep.dependencies:
                if getattr(sub.call, "__name__", "") in ("portal_user", "portal_account"):
                    portal = True
                if getattr(sub.call, "__name__", "") == "get_current_user":
                    authed = True
        for m in r.methods - {"HEAD", "OPTIONS"}:
            out[(m, path)] = {"perms": perms, "portal": portal, "authed": authed}
    return out


MATRIX = _route_perms()


def _req(m, url, **kw):
    for attempt in range(3):
        try:
            return requests.request(m, url, **kw)
        except requests.exceptions.ConnectionError:
            if attempt == 2:
                raise
            time.sleep(2)


def _fill(path):
    while "{" in path:
        a, b = path.index("{"), path.index("}")
        path = path[:a] + "00000000-0000-0000-0000-000000000000" + path[b + 1 :]
    return path


def test_every_non_public_route_is_guarded():
    unguarded = [
        k
        for k, v in MATRIX.items()
        if not (k[1].startswith("/api/public") or k[1] in OPEN_EXACT or v["perms"] or v["portal"] or v["authed"])
    ]
    assert not unguarded, unguarded


def test_matrix_file_matches_runtime(tmp_path):
    """Write the derived matrix next to the code so reviewers can diff it; fail if a tracked copy exists and differs."""
    import json

    target = os.path.join(os.path.dirname(__file__), "..", "security", "permission_matrix.json")
    doc = {
        f"{m} {p}": sorted(v["perms"])
        if v["perms"]
        else (["<portal>"] if v["portal"] else (["<authenticated>"] if v["authed"] else ["<public>"]))
        for (m, p), v in sorted(MATRIX.items())
    }
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(target):
        assert json.loads(Path(target).read_text()) == doc, (
            "security/permission_matrix.json is stale — regenerate by deleting it and re-running this test"
        )
    else:
        Path(target).write_text(json.dumps(doc, indent=1, sort_keys=True))


@pytest.mark.parametrize("who", ["anonymous", "portal"])
def test_anonymous_and_portal_tokens_rejected_everywhere(base_url, who):
    headers = {}
    if who == "portal":
        r = requests.post(f"{base_url}/api/portal/auth/login", json={"phone": "9431023456", "password": "Buyer@12345"})
        assert r.status_code == 200, r.text
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
    bad = []
    for (m, p), v in MATRIX.items():
        if (
            p.startswith("/api/public")
            or p in OPEN_EXACT
            or p.startswith(ALWAYS_SKIP)
            or (who == "portal" and v["portal"])
        ):
            continue
        r = _req(
            m, base_url + _fill(p), headers=headers, json={} if m in ("POST", "PATCH", "PUT") else None, timeout=20
        )
        if r.status_code not in (401, 403):
            bad.append((who, m, p, r.status_code))
    assert not bad, bad


ROLE_USERS = {
    "Sales": ("sales@kkt.in", TEST_PASSWORD),
    "Accounts": ("accounts@kkt.in", TEST_PASSWORD),
    "Employee": ("employee@kkt.in", TEST_PASSWORD),
}


@pytest.mark.parametrize("role", list(ROLE_USERS))
def test_roles_denied_where_permission_missing(base_url, role):
    from permissions import SYSTEM_ROLES

    email, pw = ROLE_USERS[role]
    r = requests.post(f"{base_url}/api/auth/login", json={"email": email, "password": pw})
    if r.status_code != 200:
        pytest.skip(f"{email} not seeded")
    headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
    have = set(SYSTEM_ROLES[role]["permissions"])
    bad = []
    for (m, p), v in MATRIX.items():
        if not v["perms"] or p.startswith(ALWAYS_SKIP) or m != "GET":
            continue
        if v["perms"] & have:
            continue  # allowed by at least one accepted permission
        rr = _req("GET", base_url + _fill(p), headers=headers, timeout=20)
        if rr.status_code != 403:
            bad.append((role, m, p, rr.status_code))
    assert not bad, bad
