"""STP (REQ-1479…1485): /privacy and /account-deletion. Static checks of the page source: plain public pages (no API,
no session, outside the router and the lock curtain), no contact email invented, the facts the page states match the
code they rest on (memory/qa/phaseSTP/claims.md lists every sentence → path:line)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = (ROOT / "frontend/src/pages/public/StorePages.jsx").read_text()
APP = (ROOT / "frontend/src/App.js").read_text()
LOGIN = (ROOT / "frontend/src/pages/Login.jsx").read_text()
B = ROOT / "backend"


def test_pages_make_no_call_and_import_nothing_but_the_base_path():
    imports = re.findall(r"^import .*$", PAGE, re.MULTILINE)
    assert imports == ['import { BASE_PATH } from "@/lib/api";']
    assert not re.search(r"\b(api|fetch|axios|useAuth|localStorage|sessionStorage|document\.cookie)\b[.(]", PAGE)


def test_pages_open_before_the_router_and_under_the_lock_curtain():
    store, curtain = APP.index("if (STORE)"), APP.index("if (locked) return <Curtain />")
    assert store < curtain and "match(/^\\/(privacy|account-deletion)\\/?$/)" in APP


def test_no_invented_contact_and_a_last_updated_date():
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", PAGE)  # no email address at all
    assert re.search(r'const UPDATED = "\d{1,2} \w+ 20\d\d";', PAGE)
    assert "company's Owner" in PAGE


def test_login_footer_links_both_pages():
    assert 'data-testid="login-footer-privacy"' in LOGIN and 'data-testid="login-footer-account-deletion"' in LOGIN


def test_the_stated_facts_still_hold_in_the_code():
    rd = lambda p: (B / p).read_text()
    assert "hash_password(pin)" in rd("services/staff_auth.py") and "bcrypt" in rd("core/passwords.py")
    assert 'out[f"{f}_enc"] = encrypt_field(val)' in rd("services/kyc.py") and "Fernet" in rd("crypto.py")
    assert "hashlib.sha256" in rd("services/owner_app.py")
    assert "expireAfterSeconds=24 * 3600" in rd("routers/universal.py")
    assert 'REFRESH_TOKEN_DAYS") or "7"' in rd("routers/auth.py")  # F3 form: unset or empty → 7 days
    users = rd("routers/users.py")
    assert "@router.delete" not in users  # deactivated, not erased
    assert not re.search(r"@router\.(put|patch|delete)", rd("routers/history.py"))
    assert "var PH_PUBLIC = [];" in (ROOT / "frontend/public/index.html").read_text()  # PH1: no analytics here
