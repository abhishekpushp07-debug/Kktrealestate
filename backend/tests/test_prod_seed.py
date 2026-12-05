"""Empty DB start: a production ERP_PUBLIC_URL gets the company shell + owner only; a preview host gets the full demo."""

import os
import subprocess
import sys
import uuid

import pytest
from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = (
    "import asyncio, sys; sys.path.insert(0, '.')\n"
    "import seed\nfrom services import owner_bootstrap as ob\n"
    "async def m():\n    await seed.seed_if_empty(); print('owner', await ob.ensure_owner())\n"
    "asyncio.run(m())\n"
)


def _start(url):
    name = f"kkt_seedtest_{uuid.uuid4().hex[:8]}"
    env = {**os.environ, "DB_NAME": name, "ERP_PUBLIC_URL": url, "OWNER_BOOTSTRAP_EMAIL": "owner@example.test",
           "OWNER_BOOTSTRAP_PASSWORD": "Owner#Test-2026"}  # fmt: skip
    r = subprocess.run([sys.executable, "-c", RUN], cwd=ROOT, env=env, capture_output=True, text=True, timeout=280)
    assert r.returncode == 0, r.stderr[-1500:]
    return name, MongoClient(os.environ["MONGO_URL"])[name]


@pytest.mark.parametrize("url", ["https://www.billpe.com", "https://kkt-erp.emergent.host", ""])
def test_empty_production_db_gets_shell_and_owner_only(url):
    name, d = _start(url)
    try:
        assert d.companies.count_documents({}) == 1 and d.roles.count_documents({"is_system": True}) >= 7
        assert [u["email"] for u in d.users.find({}, {"email": 1})] == ["owner@example.test"]
        for c in ("projects", "blocks", "flats", "customers", "bookings", "payments", "leads", "bank_accounts"):
            assert d[c].count_documents({}) == 0, c
        assert d.users.count_documents({"is_demo": True}) == 0 and d.demo_marker.count_documents({}) == 0
        assert d.payment_modes.count_documents({}) == 6  # reference lists the app's codes rely on
    finally:
        MongoClient(os.environ["MONGO_URL"]).drop_database(name)


def test_empty_preview_db_gets_the_full_demo():
    name, d = _start("https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    try:
        assert d.projects.count_documents({}) >= 2 and d.flats.count_documents({}) > 50
        assert d.users.count_documents({"email": "admin@kkt.in", "is_demo": True}) == 1
        assert d.demo_marker.count_documents({"demo": True}) == 1
    finally:
        MongoClient(os.environ["MONGO_URL"]).drop_database(name)
