"""First-launch reset: a copied preview DB on a production host → lockdown; the reset gives a clean start for good.
Runs in a subprocess per case (own DB_NAME / ERP_PUBLIC_URL), against a scratch DB built by the demo seed."""

import os
import subprocess
import sys
import uuid

from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWNER = {"OWNER_BOOTSTRAP_EMAIL": "owner@example.test", "OWNER_BOOTSTRAP_PASSWORD": "Owner#Test-2026"}
CASE = r"""
import asyncio, os, sys; sys.path.insert(0, '.')
from db import db
import seed
from services import first_launch as FL, owner_bootstrap as ob
from utils import ApiError

async def demo_db():
    os.environ["ERP_PUBLIC_URL"] = "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com"
    await seed.seed_if_empty()                      # today's preview demo + the demo marker
    os.environ["ERP_PUBLIC_URL"] = sys.argv[2]      # … now served on this host

async def refused(phrase):
    try:
        await FL.reset({"email": "owner@example.test"}, phrase); return False
    except ApiError as e:
        return e.code

async def main():
    mode = sys.argv[1]
    await demo_db()
    if mode == "prod_nomarker":
        await db.demo_marker.drop()
    locked = await FL.refresh()
    print("locked", locked)
    if mode != "copied":
        print("refused", await refused(FL.PHRASE)); return
    print("owner", await ob.ensure_owner())
    print("admin_refused", FL.login_refused("admin@kkt.in"), "owner_ok", not FL.login_refused("owner@example.test"))
    print("typo", await refused("RESET TO CLEAN STAR"))
    r = await FL.reset({"email": "owner@example.test"}, FL.PHRASE)
    print("reset", r["collections_dropped"] > 5)
    users = [u["email"] async for u in db.users.find({}, {"email": 1})]
    print("users", users, "projects", await db.projects.count_documents({}), "bookings", await db.bookings.count_documents({}))
    print("marker", await db.demo_marker.count_documents({}), "locked_after", FL.STATE["locked"], "available", await FL.copied_preview())
    print("audit", await db.audit_logs.count_documents({"action": "system.first_launch_reset"}))
    print("again", await refused(FL.PHRASE))
asyncio.run(main())
"""


def _run(mode, url):
    name = f"kkt_fltest_{uuid.uuid4().hex[:8]}"
    env = {**os.environ, **OWNER, "DB_NAME": name, "KKT_REPORT_WARMUP": "0"}
    try:
        r = subprocess.run([sys.executable, "-c", CASE, mode, url], cwd=ROOT, env=env, capture_output=True,
                           text=True, timeout=290)  # fmt: skip
        assert r.returncode == 0, r.stderr[-2000:]
        return dict(line.split(" ", 1) for line in r.stdout.strip().splitlines() if " " in line)
    finally:
        MongoClient(os.environ["MONGO_URL"]).drop_database(name)


def test_copied_preview_on_prod_locks_then_resets_clean():
    o = _run("copied", "https://www.billpe.com")
    assert o["locked"] == "True" and o["owner"] == "created"
    assert o["admin_refused"] == "True owner_ok True" and o["typo"] == "PHRASE_MISMATCH"
    assert o["reset"] == "True"
    assert o["users"] == "['owner@example.test'] projects 0 bookings 0"
    assert o["marker"] == "0 locked_after False available False" and o["audit"] == "1"
    assert o["again"] == "NOT_ALLOWED"  # gone for good


def test_preview_host_never_offers_the_reset():
    o = _run("preview", "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    assert o["locked"] == "False" and o["refused"] == "NOT_ALLOWED"


def test_real_prod_db_without_marker_never_allows_it():
    o = _run("prod_nomarker", "https://www.billpe.com")
    assert o["locked"] == "False" and o["refused"] == "NOT_ALLOWED"
