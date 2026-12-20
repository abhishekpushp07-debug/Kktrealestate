"""DEP B3b (CVE-2025-62727, Starlette < 0.49.1): the Range guard in BodyCapMiddleware, on every route. One plain byte
range passes untouched (the export download answers 206 as before); 2+ ranges, a > 100-char value or a malformed one
get 416 in our error shape before Starlette parses it; the CVE shape (thousands of overlapping ranges) is refused fast."""

import json
import os
import subprocess
import sys
import time

import requests

from tests.conftest import BASE


def _export_link(admin_headers) -> str:
    import jwt

    claims = jwt.decode(admin_headers["Authorization"][7:], options={"verify_signature": False})
    code = f"""
import asyncio, json, sys
sys.path.insert(0, '.')
from routers import exports as ex
async def go():
    async def produce():
        return [[f"row {{i}}", i] for i in range(3_000)]
    owner = {{"id": {claims["sub"]!r}, "company_id": {claims["cid"]!r}}}
    job = await ex.start_export(owner, "collections", "Collections", "as of today", ["Name", "Amount"], produce, ["TOTAL", 3000])
    await asyncio.sleep(2)
    print(json.dumps(job, default=str))
asyncio.run(go())
"""  # fmt: skip
    out = subprocess.run([sys.executable, "-c", code], cwd=os.path.join(os.path.dirname(__file__), ".."),
                         capture_output=True, text=True, timeout=120, env={**os.environ}, check=False)  # fmt: skip
    assert out.returncode == 0, out.stderr[-1500:]
    job = json.loads(out.stdout.strip().splitlines()[-1])
    for _ in range(40):
        e = requests.get(f"{BASE}/api/exports/{job['id']}", headers=admin_headers, timeout=30).json()
        if e["status"] in ("DONE", "FAILED"):
            break
        time.sleep(0.5)
    assert e["status"] == "DONE" and e["download_url"], e
    return f"{BASE}{e['download_url']}"


def test_one_range_on_the_export_download_is_served_as_before(admin_headers):
    url = _export_link(admin_headers)
    full = requests.get(url, timeout=60)
    assert full.status_code == 200 and len(full.content) > 200
    for rng, part in (("bytes=0-99", full.content[:100]), ("bytes=100-", full.content[100:]), ("bytes=-50", full.content[-50:])):  # fmt: skip
        r = requests.get(url, headers={"Range": rng}, timeout=60)
        assert r.status_code == 206 and r.content == part, (rng, r.status_code)


def test_many_long_or_malformed_ranges_are_416_in_our_shape(admin_headers):
    url = _export_link(admin_headers)
    bad = [
        "bytes=0-1,5-9",
        "bytes=0-10, 20-30",
        "bytes=" + "1" * 120 + "-",
        "bytes=abc",
        "items=0-9",
        "bytes=",
        "bytes=5",
    ]
    for v in bad:
        r = requests.get(url, headers={"Range": v}, timeout=60)
        j = r.json()
        assert r.status_code == 416 and j["code"] == "RANGE_NOT_SATISFIABLE" and j["error"]["request_id"], (
            v,
            r.status_code,
        )
    r = requests.get(
        f"{BASE}/api/health", headers={"Range": "bytes=0-1,2-3"}, timeout=30
    )  # every route, not only files
    assert r.status_code == 416


def test_the_cve_shape_is_refused_fast(admin_headers):
    url = _export_link(admin_headers)
    shapes = [
        ",".join(f"{i}-{i + 5000}" for i in range(n)) for n in (1000, 5000)
    ]  # overlapping (5,000: a 59 KB header)
    shapes.append(
        ",".join(f"{i * 20}-{i * 20 + 9}" for i in range(5000, 0, -1))
    )  # disjoint, reversed: ~1.6 s CPU unguarded
    for n, cve in enumerate("bytes=" + x for x in shapes):
        t = time.perf_counter()
        r = requests.get(url, headers={"Range": cve}, timeout=60)
        took = time.perf_counter() - t
        assert r.status_code == 416 and took < 0.5, (n, r.status_code, took)
