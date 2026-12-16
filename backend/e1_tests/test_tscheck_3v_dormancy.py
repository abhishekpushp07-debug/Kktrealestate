"""Phase 3V r1: right after a backend restart, Supabase routing is on — existing file opens 200 first try, Test storage all ✓."""
import time
from conftest import BASE, login

FID = "5fdb5b86-fc10-4a20-b725-165488ab158e"  # existing kkt-docs file (read only)


def test_existing_supabase_file_opens_first_try_and_storage_ok():
    c = login("admin@kkt.in", fresh=True)
    r = c.get(f"/files/{FID}/url")
    assert r.status_code == 200, r.text
    u = r.json()["url"]
    g = c.get(u if u.startswith("http") else BASE[:-4] + u, follow_redirects=True)
    assert g.status_code == 200 and g.content, (g.status_code, g.text[:200])
    t0 = time.time()
    s = c.post("/admin/ops/storage/test")
    assert s.status_code == 200, s.text
    j = s.json()
    assert j["ok"] and {b["bucket"] for b in j["buckets"] if b["ok"]} >= {"app storage", "kkt-media", "kkt-docs", "kkt-kyc"}, j
    assert time.time() - t0 < 10
