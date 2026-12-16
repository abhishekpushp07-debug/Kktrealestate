"""Phase 3SB: Supabase dormant; ops reports it; media limits 500 MB."""
from _h3j import admin


def test_ops_supabase_dormant():
    c = admin(); r = c.get("/admin/ops"); assert r.status_code == 200
    t = r.text.lower()
    assert "supabase" in t and "service_role" not in t, r.text[:500]


def test_media_limits():
    r = admin().get("/media/limits"); assert r.status_code == 200, r.text
    assert r.json()["max_bytes"] == 500 * 1024 * 1024, r.text
