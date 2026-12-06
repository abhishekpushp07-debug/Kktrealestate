"""3SB Q-84 media speed against the fake Supabase, same-region (0 ms) and cross-region (250 ms injected per server ⇄
Supabase call). Writes /app/memory/qa/phase3sb/q84.json. Run on its own: pytest tests/test_phase3sb_perf.py -p no:xdist"""

import concurrent.futures as cf
import json
import os
import time

import httpx
import pytest
import requests

from tests.conftest import BASE
from tests.test_phase3sb import _hdr, _pdf, _png, _sign

pytestmark = pytest.mark.skipif(os.environ.get("KKT_MEDIA_PERF") != "1", reason="perf run: KKT_MEDIA_PERF=1")
FAKE = os.environ["KKT_SUPABASE_URL"]
OUT = "/app/memory/qa/phase3sb/q84.json"


def p95(xs):
    xs = sorted(xs)
    return round(xs[max(0, int(len(xs) * 0.95) - 1)], 1)


def _ms(fn):
    t0 = time.perf_counter()
    r = fn()
    return (time.perf_counter() - t0) * 1000, r


def _round(A, n=20):
    sign, conf, view = [], [], []
    for _ in range(n):
        data = _pdf()
        t, r = _ms(
            lambda data=data: _sign(A, "perf.pdf", data, kind="agreement", entity_type="project", entity_id="perf-3sb")
        )
        sign.append(t)
        s = r.json()
        httpx.put(s["signed_url"], content=data, headers={"Content-Type": s["content_type"]})
        t, c = _ms(
            lambda s=s: requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=30)
        )
        assert c.status_code == 201, c.text
        conf.append(t)
    items = requests.get(
        f"{BASE}/api/files", params={"entity_id": "perf-3sb-pics", "limit": 50}, headers=A, timeout=60
    ).json()["items"]
    for f in items[:n]:  # list call pre-signed the page → each thumbnail redirect is a cache hit
        t, r = _ms(lambda f=f: requests.get(f"{BASE}{f['variants']['thumb']}", allow_redirects=False, timeout=30))
        assert r.status_code == 307
        view.append(t)
    return {"sign_p95_ms": p95(sign), "confirm_p95_ms": p95(conf), "view_p95_ms": p95(view)}


def _first_paint(A):
    """List of 50 thumbnails: list call (one batch signing) + 50 thumbnails over 6 parallel browser connections."""
    runs = []
    for _ in range(5):
        t0 = time.perf_counter()
        items = requests.get(
            f"{BASE}/api/files", params={"entity_id": "perf-3sb-pics", "limit": 50}, headers=A, timeout=60
        ).json()["items"]
        with cf.ThreadPoolExecutor(6) as ex:
            list(ex.map(lambda f: requests.get(f"{BASE}{f['variants']['thumb']}", timeout=30).content, items))
        runs.append((time.perf_counter() - t0) * 1000)
        assert len(items) == 50
    return p95(runs)


def test_q84_media_speed():
    A = _hdr("admin@kkt.in")
    have = requests.get(
        f"{BASE}/api/files", params={"entity_id": "perf-3sb-pics", "limit": 60}, headers=A, timeout=60
    ).json()["items"]
    for i in range(50 - len(have)):
        data = _png(900, 600, 100 + i)
        s = _sign(A, f"pic{i}.png", data, kind="site_photo", entity_type="project", entity_id="perf-3sb-pics").json()
        if s["mode"] == "signed":
            httpx.put(s["signed_url"], content=data, headers={"Content-Type": s["content_type"]})
        requests.post(f"{BASE}/api/media/uploads/{s['upload_id']}/confirm", headers=A, timeout=30)
    end = time.time() + 120
    while time.time() < end:
        items = requests.get(
            f"{BASE}/api/files", params={"entity_id": "perf-3sb-pics", "limit": 50}, headers=A, timeout=60
        ).json()["items"]
        if len(items) == 50 and all(x["variants"].get("thumb") for x in items):
            break
        time.sleep(1)
    out = {}
    try:
        for label, ms in (("same_region_0ms", 0), ("cross_region_250ms", 250)):
            httpx.post(f"{FAKE}/delay?ms={ms}")
            r = _round(A)
            r["list50_first_paint_p95_ms"] = _first_paint(A)
            out[label] = r
    finally:
        httpx.post(f"{FAKE}/delay?ms=0")
    out["targets"] = {
        "must": {"sign": 150, "confirm": 400, "view": 100, "list50": 1000},
        "cross_region_must": {"sign": 400, "confirm": 700, "view": 100, "list50": 1000},
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=2)
    s, x = out["same_region_0ms"], out["cross_region_250ms"]
    assert (
        s["sign_p95_ms"] <= 150
        and s["confirm_p95_ms"] <= 400
        and s["view_p95_ms"] <= 100
        and s["list50_first_paint_p95_ms"] <= 1000
    ), out
    assert (
        x["sign_p95_ms"] <= 400
        and x["confirm_p95_ms"] <= 700
        and x["view_p95_ms"] <= 100
        and x["list50_first_paint_p95_ms"] <= 1000
    ), out
