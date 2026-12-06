"""A3-5 lab timings on a copy of the preview DB served on :8075 (never the demo DB):
Q-148 status-change API p95 for 1 and 200 flats (30 trials each way) and Q-146 Building view on a phone profile
(390 px, 4× CPU, Fast 4G) for a 30-floor × 8 tower and the project skyline. Usage: python tools/lab/a3_timing.py FE_URL"""

import asyncio
import json
import os
import statistics
import sys
import time
import uuid

import requests
from playwright.async_api import async_playwright

API = "http://127.0.0.1:8075/api"
FE = sys.argv[1].rstrip("/")
PW = os.environ["DEMO_PASSWORD"]


def p95(xs):
    xs = sorted(xs)
    return round(xs[max(0, int(0.95 * len(xs)) - 1)], 1)


def summary(xs):
    return {"n": len(xs), "p50": round(statistics.median(xs), 1), "p95": p95(xs), "max": round(max(xs), 1)}


tok = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": PW}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
proj = requests.get(f"{API}/projects", headers=H, params={"search": "Shree Ganesh Heights"}).json()["items"][0]
pdoc = requests.get(f"{API}/projects/{proj['id']}", headers=H).json()
tz = next((b for b in pdoc["blocks"] if b["name"] == "Tower Z"), None)
if not tz:
    bt = requests.get(f"{API}/blocks/{pdoc['blocks'][0]['id']}", headers=H).json()["block_type_id"]
    ft = requests.get(f"{API}/master/flat-types", headers=H, params={"page_size": 100}).json()["items"][0]["id"]
    body = {
        "project_id": proj["id"],
        "block_type_id": bt,
        "name": "Tower Z",
        "code": "Z",
        "floors": 30,
        "flats_per_floor": 8,
        "position_flat_types": [{"position": i, "flat_type_id": ft} for i in range(1, 9)],
    }
    r = requests.post(f"{API}/blocks", json=body, headers={**H, "Idempotency-Key": str(uuid.uuid4())})
    assert r.status_code in (200, 201), r.text[:300]
    tz = r.json()
grid = requests.get(f"{API}/blocks/{tz['id']}/grid", headers=H).json()
ids = [f["id"] for fl in grid["floors"] for f in fl["flats"] if f["status"] == "Available"]
print("Tower Z flats", len(ids))


def change(flat_ids, status):
    body = {"flat_ids": flat_ids, "status": status, "reason": "a3 timing lab"}
    t = time.perf_counter()
    r = requests.post(f"{API}/inventory/status", json=body, headers={**H, "Idempotency-Key": str(uuid.uuid4())})
    ms = (time.perf_counter() - t) * 1000
    assert r.status_code == 200 and len(r.json()["changed"]) == len(flat_ids), r.text[:300]
    return ms


out = {}
for n in (1, 200):
    fwd, back = [], []
    for i in range(30):
        sel = ids[(i * n) % len(ids) :][:n] if n == 1 else ids[:200]
        fwd.append(change(sel, "Blocked"))
        back.append(change(sel, "Available"))
    out[f"Q-148 {n} flat(s) → Blocked"] = summary(fwd)
    out[f"Q-148 {n} flat(s) → Available"] = summary(back)
print(json.dumps(out, indent=1))


async def phone():
    tower, sky = [], []
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        backend = os.environ["FE_BACKEND"].rstrip("/")

        async def fwd(route):
            url = route.request.url.replace(backend, "http://127.0.0.1:8075")
            await route.fulfill(response=await route.fetch(url=url))

        await ctx.route(f"{backend}/api/**", fwd)
        pg = await ctx.new_page()
        cdp = await ctx.new_cdp_session(pg)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await cdp.send("Network.enable")
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 60,
                                                             "downloadThroughput": 9e6 / 8, "uploadThroughput": 1.5e6 / 8})  # fmt: skip
        await pg.goto(FE + "/login")
        await pg.fill("input[type=email]", "admin@kkt.in")
        await pg.fill("input[type=password]", PW)
        await pg.keyboard.press("Enter")
        await pg.wait_for_url(lambda u: "/login" not in u, timeout=90000)
        n_blocks = len(pdoc["blocks"]) + (0 if any(b["name"] == "Tower Z" for b in pdoc["blocks"]) else 1)
        for _ in range(30):
            t = time.perf_counter()
            await pg.goto(f"{FE}/inventory/building?project={proj['id']}")
            await pg.wait_for_function(f"document.querySelectorAll('[data-testid^=bv-skyline-]').length >= {n_blocks} && "
                                       "document.querySelector('[data-testid^=bv-tower-] [data-testid^=bv-tile-]')", timeout=60000)  # fmt: skip
            sky.append((time.perf_counter() - t) * 1000)
            t = time.perf_counter()
            await pg.click(f"[data-testid=bv-skyline-{tz['id']}]")
            sel = f"[data-testid=bv-tower-{tz['id']}] [data-testid^=bv-tile-]"
            await pg.wait_for_function(f"document.querySelectorAll('{sel}').length >= 240", timeout=60000)
            tower.append((time.perf_counter() - t) * 1000)
        await br.close()
    return {
        "Q-146 skyline (load → all towers + first elevation drawn)": summary(sky),
        "Q-146 30×8 tower (tap → 240 tiles drawn, data already loaded)": summary(tower),
    }


print(json.dumps(asyncio.run(phone()), indent=1))
