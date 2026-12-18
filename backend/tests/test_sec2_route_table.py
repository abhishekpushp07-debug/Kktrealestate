"""SEC2: no two routes of the live app share a method + path (the second one would never be reached, so a guard or a fix
on it would silently do nothing — the BKA-LIFE L3 refunds read was such a pair). Test-only; proven by adding a temporary
duplicate locally (it fails) and removing it (it passes), never committed."""

from collections import Counter

from fastapi.routing import APIRoute


def test_no_duplicate_method_and_path():
    import server

    seen = Counter((m, r.path) for r in server.app.routes if isinstance(r, APIRoute) for m in r.methods)
    dup = sorted(f"{m} {p}" for (m, p), n in seen.items() if n > 1)
    assert not dup, f"routes served twice (the later one is dead): {dup}"
