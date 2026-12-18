"""3SB real-project smoke (≤ 1 KB, before any migration): private buckets, upload, signed view, signed-link expiry,
public-URL refusal, delete; plus latency (cold + pooled) and whatever region hints the project's responses carry.
On success writes settings.supabase_smoke {ok, host} — the switch-on gate. Never prints the key.
Usage: python -m tools.supa_real_smoke [--switch-on]"""

import argparse
import asyncio
import json
import os
import statistics
import sys
import time
import uuid
from datetime import UTC, datetime
from urllib.parse import urlparse

import httpx

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6300010000000500010d0a2db40000000049454e44ae426082"
)  # 1×1 PNG, 70 B


async def main(a):
    import supa
    from db import db

    assert supa.active() and supa.is_real(), "real Supabase keys are not set"
    url = supa._cfg()[0]
    host = urlparse(url).hostname
    res, ok = {"host": host, "ref": host.split(".")[0], "at": datetime.now(UTC).isoformat()}, True

    def step(name, cond, **kw):
        nonlocal ok
        ok &= bool(cond)
        res[name] = {"ok": bool(cond), **kw}

    async with httpx.AsyncClient(http2=True, timeout=20) as c:  # cold: new TLS each time
        cold = []
        for _ in range(3):
            async with httpx.AsyncClient(http2=True, timeout=20) as c1:
                t0 = time.perf_counter()
                r = await c1.get(f"{url}/storage/v1/bucket", headers=supa._headers())
                cold.append(round((time.perf_counter() - t0) * 1000, 1))
        hints = {
            k: v
            for k, v in r.headers.items()
            if any(w in k.lower() for w in ("region", "ray", "colo", "sb-", "server"))
        }
        warm = [await supa.ping() for _ in range(10)]
        res["latency_ms"] = {"cold_tls": cold, "pooled_median": statistics.median(warm), "pooled_all": warm}
        res["region_hints"] = hints

        buckets = await supa.ensure_buckets()
        step("buckets_private", len(buckets) == 3 and all(not b["public"] for b in buckets), buckets=buckets)

        path = f"{supa.env_name()}/_smoke/photo/{uuid.uuid4().hex}.png"
        t0 = time.perf_counter()
        k = await supa.put("kkt-media", path, PNG, "image/png")
        step(
            "upload",
            await supa.head("kkt-media", path) is not None,
            bytes=len(PNG),
            ms=round((time.perf_counter() - t0) * 1000, 1),
        )

        r = await c.get(f"{url}/storage/v1/object/public/kkt-media/{path}")
        step("public_url_refused", r.status_code >= 400, status=r.status_code)
        r = await c.get(f"{url}/storage/v1/object/kkt-media/{path}")
        step("anonymous_read_refused", r.status_code >= 400, status=r.status_code)

        v = await supa.sign_view("kkt-media", path, 60)
        r = await c.get(v)
        step("signed_view", r.status_code == 200 and r.content == PNG, status=r.status_code)
        short = await supa.sign_view("kkt-media", path, 2)
        await asyncio.sleep(5)
        r = await c.get(short)
        step("signed_link_expires", r.status_code >= 400, status=r.status_code)

        await supa.delete("kkt-media", [path])
        step("delete", await supa.head("kkt-media", path) is None, key=k.split("/_smoke/")[0] + "/_smoke/…")

    res["ok"] = ok
    await db.settings.update_one({"key": "supabase_smoke"}, {"$set": {"value": res}}, upsert=True)
    print(json.dumps(res, indent=1))
    if ok and a.switch_on:
        from services import media

        print("switch_on", json.dumps(await media.switch_on(), default=str))
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--switch-on", action="store_true")
    sys.exit(0 if asyncio.run(main(ap.parse_args())) else 1)
