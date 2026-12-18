"""JRN-171/172: all 50 v3 reports open with Server-Timing total <= 300 ms first and repeat."""
from _h3i import st


def test_fifty_reports_fast(api):
    segs = api.get("/reports/v3").json()["segments"]
    keys = [t["key"] for s in segs for t in s["tiles"]]
    assert len(segs) == 5 and len(keys) == 50
    slow, bad = [], []
    for k in keys:
        for i in range(2):
            r = api.get(f"/reports/v3/{k}")
            if r.status_code != 200 or "rows" not in r.json():
                bad.append((k, r.status_code))
            t = st(r)
            if t is None or t > 300:
                slow.append((k, i, t))
    assert not bad, bad
    assert not slow, slow
