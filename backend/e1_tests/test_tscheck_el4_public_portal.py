import httpx
from conftest import BASE
from _el import BYP, ensure_codes, lock, unlock


def codes():
    return [httpx.get(f"{BASE}/{p}", headers=BYP, timeout=30).status_code
            for p in ("public/home", "public/projects", "portal/config")]


def test_public_up_portal_down_while_locked():
    ensure_codes()
    assert codes() == [200, 200, 200]
    lock()
    try:
        assert codes() == [200, 200, 404]
    finally:
        unlock()
    assert codes() == [200, 200, 200]
