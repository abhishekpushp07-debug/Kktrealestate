"""Deploy readiness (round 3): folder from the live URL, idempotent start-up on a production-like copy, and the
Supabase path on a fresh separate project (smoke → buckets → routing → leader-only migration). QA only."""

import asyncio
import json
import os
import subprocess
import sys
import time

HERE = "/app/backend"
sys.path.insert(0, HERE)
COPY = "kkt_deploycheck"
SKIP = {
    "audit_logs",
    "locks",
    "request_metrics",
    "job_runs",
    "http_metrics",
    "slow_queries",
    "sessions",
    "settings",
}


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=HERE)


def step(name, ok, detail=""):
    print(json.dumps({"step": name, "ok": bool(ok), "detail": detail}, default=str))
    return ok


BOOT = r"""
import asyncio, json, os, sys
sys.path.insert(0, "/app/backend")
import server
from db import db
async def main():
    async with server.app.router.lifespan_context(server.app):
        await asyncio.sleep(float(os.environ.get("BOOT_WAIT", "20")))
        names = sorted(await db.list_collection_names())
        print(json.dumps({n: await db[n].count_documents({}) for n in names}), flush=True)
asyncio.run(main())
"""

FRESH = r"""
import asyncio, json, os, sys
sys.path.insert(0, "/app/backend")
import supa
from services import media, leader
order = []
supa.is_real = lambda: True  # the fake stands in for a brand-new real project
real_smoke = media._fresh_project_smoke
async def smoke():
    order.append("smoke")
    os.environ.pop("KKT_STORAGE_GUARD", None)
    return await real_smoke()
media._fresh_project_smoke = smoke
eb = supa.ensure_buckets
async def buckets():
    order.append("buckets")
    return await eb()
supa.ensure_buckets = buckets
mr = media._migration_runner
async def runner():
    order.append("migration:" + ("leader" if (await leader.try_acquire(media.MIG_LOCK))[0] else "not-leader"))
    return await mr()
media._migration_runner = runner
async def main():
    out = await media.switch_on_until_ready(every=1, tries=3)
    await asyncio.sleep(3)
    order.append("routing:" + ("on" if supa.routing_on() else "off"))
    print(json.dumps({"order": order, "out": out, "folder": supa.env_name()}))
asyncio.run(main())
"""


def main():
    ok = True
    env = {k: v for k, v in os.environ.items()}
    # 1. folder from the live host
    for url, want in (("https://erp.kktconstructions.com", "prod"), ("", None),
                      ("https://owner-app-restore--8bh5oyu4.preview.emergentagent.com", "preview")):  # fmt: skip
        r = subprocess.run([sys.executable, "-c", "import supa; print(supa.env_name())"], cwd=HERE,
                           env={**env, "ERP_PUBLIC_URL": url}, capture_output=True, text=True)  # fmt: skip
        ok &= step(
            f"folder for {url or '(empty)'}",
            r.stdout.strip() == str(want),
            r.stdout.strip(),
        )
    # 2. idempotent start-up on a production-like copy (Supabase off for this step)
    sh(f"mongosh --quiet --eval 'db.getSiblingDB(\"{COPY}\").dropDatabase()'")
    r = sh(f"mongodump --uri={env['MONGO_URL']} --db=test_database --archive --quiet | "
           f"mongorestore --uri={env['MONGO_URL']} --archive --nsFrom='test_database.*' --nsTo='{COPY}.*' --quiet")  # fmt: skip
    ok &= step(
        "copy test_database → kkt_deploycheck", r.returncode == 0, r.stderr[-200:]
    )
    benv = {**env, "DB_NAME": COPY, "SUPABASE_URL": "", "SUPABASE_SERVICE_ROLE_KEY": "", "KKT_SUPABASE_URL": "",
            "ERP_PUBLIC_URL": "https://erp.kktconstructions.com", "KKT_STORAGE_GUARD": "1"}  # fmt: skip
    counts = []
    for i in (1, 2):
        r = subprocess.run(
            [sys.executable, "-c", BOOT],
            cwd=HERE,
            env=benv,
            capture_output=True,
            text=True,
            timeout=300,
        )
        try:
            counts.append(
                json.loads(
                    next(
                        x
                        for x in reversed(r.stdout.strip().splitlines())
                        if x.startswith("{")
                    )
                )
            )
        except Exception:  # noqa: BLE001
            counts.append({})
            print(r.stderr[-1500:])
        step(f"start-up {i}", bool(counts[-1]), f"{len(counts[-1])} collections")
    diff = {k: (counts[0].get(k), counts[1].get(k)) for k in set(counts[0]) | set(counts[1])
            if k not in SKIP and counts[0].get(k) != counts[1].get(k)}  # fmt: skip
    ok &= step(
        "second start-up changes no business collection",
        bool(counts[0]) and not diff,
        diff,
    )
    # 3. fresh separate project: smoke → buckets → routing → leader-only migration
    sh("pkill -f 'KKT_FAKE_SUPABASE_PORT=8097' ; rm -rf /tmp/kkt_fresh_project")
    fenv = {
        **env,
        "KKT_FAKE_SUPABASE_PORT": "8097",
        "KKT_FAKE_SUPABASE_DIR": "/tmp/kkt_fresh_project",
    }
    fake = subprocess.Popen([sys.executable, "tools/fake_supabase.py"], cwd=HERE, env=fenv,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # fmt: skip
    time.sleep(2)
    try:
        key = sh(
            "python3 -c 'import tools.fake_supabase as f; print(f.KEY)'"
        ).stdout.strip()
        menv = {
            **benv,
            "KKT_SUPABASE_URL": "http://127.0.0.1:8097",
            "KKT_SUPABASE_KEY": key,
            "KKT_LEASE_TTL": "6",
        }
        menv.pop("KKT_STORAGE_GUARD")
        sh(
            f'mongosh --quiet --eval \'db.getSiblingDB("{COPY}").settings.deleteMany({{key: {{$in: ["supabase_smoke", "media_migration"]}}}})\''
        )
        r = subprocess.run(
            [sys.executable, "-c", FRESH],
            cwd=HERE,
            env=menv,
            capture_output=True,
            text=True,
            timeout=600,
        )
        try:
            out = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:  # noqa: BLE001
            out = {"order": [], "err": r.stderr[-1500:]}
        o = out["order"]
        ok &= step("fresh project order", o[:2] == ["smoke", "buckets"] and "routing:on" in o
                   and any(x == "migration:leader" for x in o), out)  # fmt: skip
    finally:
        fake.terminate()
        sh(f"mongosh --quiet --eval 'db.getSiblingDB(\"{COPY}\").dropDatabase()'")
    print(json.dumps({"deploy_check_ok": bool(ok)}))


if __name__ == "__main__":
    asyncio.run(asyncio.sleep(0))
    main()
