"""Phase A1-a: Powerful reports foundation + FIN-1 Money Position."""

import fcntl
import json
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token

API = f"{BASE}/api"
V3 = {"2022-01": "Champagne-gold", "GGV": "Sapphire", "SGH": "Burgundy", "YE": "Jade"}
V3_TOWERS = {("2022-01", "Block A"): "Emerald", ("2022-01", "TOWER B"): "Amethyst", ("GGV", "Villa Block P (Premium)"): "Topaz",
             ("GGV", "Villa Block V"): "Royal Teal", ("SGH", "Tower A"): "Ruby", ("SGH", "Tower B"): "Indigo",
             ("SGH", "Tower C"): "Copper", ("YE", "Orion"): "Rose-gold"}  # fmt: skip


def _db():
    import os

    return MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _fin1(h, filters=None):
    r = requests.post(f"{API}/powerful/fin/FIN-1", json={"filters": filters or {}}, headers=h, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


def test_jewels_lazy_stable_concurrent_and_match_gallery_v3(admin_headers):
    db = _db()
    db.jewel_assignments.delete_many({})
    with ThreadPoolExecutor(6) as ex:  # six copies asking at once must converge on one stored jewel each
        metas = list(
            ex.map(lambda _: requests.get(f"{API}/powerful/meta", headers=admin_headers, timeout=60).json(), range(6))
        )
    own = {"company_id": db.users.find_one({"email": "admin@kkt.in"})["company_id"]}  # MC2: other companies exist
    n_ref = db.projects.count_documents(own) + db.blocks.count_documents(own)
    assert db.jewel_assignments.count_documents(own) == n_ref
    m = metas[0]
    assert all(x["projects"] == m["projects"] and x["towers"] == m["towers"] for x in metas)
    code = {p["id"]: p["code"] for p in m["projects"]}
    got_p = {p["code"]: p["jewel"] for p in m["projects"]}
    assert {k: got_p.get(k) for k in V3} == V3  # parallel tests may add projects; the gallery ones keep v3
    got = {(code[t["project_id"]], t["name"]): t["jewel"] for t in m["towers"]}
    assert all(got[k] == v for k, v in V3_TOWERS.items() if k in got)
    proj_j = {p["id"]: p["jewel"] for p in m["projects"]}
    assert all(t["jewel"] != proj_j[t["project_id"]] for t in m["towers"])
    by_p = {}
    for t in m["towers"]:  # towers shown together (one project) never share a jewel
        by_p.setdefault(t["project_id"], []).append(t["jewel"])
    assert all(len(set(js)) == len(js) for js in by_p.values() if len(js) <= 11)
    if len(m["towers"]) <= 11:
        assert len({t["jewel"] for t in m["towers"]}) == len(m["towers"])
    db.jewel_assignments.update_one(
        {"kind": "tower"}, {"$set": {"jewel": "Ruby-test"}}
    )  # stored wins: never reassigned
    again = requests.get(f"{API}/powerful/meta", headers=admin_headers, timeout=60).json()
    assert "Ruby-test" in {t["jewel"] for t in again["towers"]}
    db.jewel_assignments.delete_many({})


def test_fin1_ties_to_ledger_and_project_statement(admin_headers):
    r = _fin1(admin_headers)
    assert r["ties_ok"] and all(x["ok"] for x in r["ties"])
    t = r["totals"]
    assert t["received"] == t["flat_received"] + t["other_received"]
    assert t["billed"] == sum(x["billed"] for x in r["towers"]) == sum(x["billed"] for x in r["projects"])
    g = {"bill_raised_paise": 0, "received_paise": 0, "balance_signed_paise": 0}
    for p in r["projects"]:
        ps = requests.get(
            f"{API}/reports/project-statement",
            params={"project_id": p["project_id"]},
            headers=admin_headers,
            timeout=60,
        ).json()
        for k in g:
            g[k] += (ps.get("grand") or ps.get("totals") or {}).get(k, 0)
    assert (t["billed"], t["received"], t["advance"] - t["due"]) == (
        g["bill_raised_paise"],
        g["received_paise"],
        g["balance_signed_paise"],
    )


def test_fin1_filters_drill_and_as_of(admin_headers):
    full = _fin1(admin_headers)
    tw = max(full["towers"], key=lambda x: x["due"])
    one = _fin1(admin_headers, {"towers": [tw["tower_id"]]})
    assert one["totals"]["billed"] == tw["billed"] and len(one["towers"]) == 1
    d = requests.post(
        f"{API}/powerful/fin/FIN-1/drill",
        json={"filters": {}, "by": "tower", "id": tw["tower_id"]},
        headers=admin_headers,
        timeout=60,
    ).json()
    assert d["count"] == tw["n"] and sum(x["due"] for x in d["rows"]) == tw["due"]
    bad = requests.post(
        f"{API}/powerful/fin/FIN-1", json={"filters": {"as_of": "2999-01-01"}}, headers=admin_headers, timeout=30
    )
    assert bad.status_code == 422
    assert requests.post(f"{API}/powerful/fin/FIN-9", json={}, headers=admin_headers, timeout=30).status_code == 404


def test_saved_views_are_per_user(admin_headers):
    v = requests.post(f"{API}/powerful/views", json={"report": "FIN-1", "name": "SGH dues", "filters": {"projects": []}, "tab": "table"},
                      headers=admin_headers, timeout=30).json()  # fmt: skip
    assert any(
        x["id"] == v["id"]
        for x in requests.get(f"{API}/powerful/views?report=FIN-1", headers=admin_headers, timeout=30).json()
    )
    acc = {"Authorization": f"Bearer {session_token('accounts@kkt.in', TEST_PASSWORD)}"}
    assert not any(
        x["id"] == v["id"] for x in requests.get(f"{API}/powerful/views?report=FIN-1", headers=acc, timeout=30).json()
    )
    assert requests.delete(f"{API}/powerful/views/{v['id']}", headers=acc, timeout=30).status_code == 404
    assert requests.delete(f"{API}/powerful/views/{v['id']}", headers=admin_headers, timeout=30).status_code == 200


@contextmanager
def account_only_login():
    """The Accounts role without P5 for the length of the block; one test at a time (parallel workers share the role)."""
    db, perm = _db(), "reports.cash_vs_account.view"
    kkt = {
        "company_id": db.companies.find_one({"company_code": "KK0001"})["id"]
    }  # other companies have an Accounts role too
    with open("/tmp/kkt_a1_accounts_role.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        db.roles.update_one({"name": "Accounts", **kkt}, {"$pull": {"permissions": perm}})
        db.settings.update_one({"key": "roles_version", **kkt}, {"$inc": {"value": 1}}, upsert=True)
        try:
            time.sleep(3)
            yield {"Authorization": f"Bearer {session_token('accounts@kkt.in', TEST_PASSWORD)}"}
        finally:
            db.roles.update_one({"name": "Accounts", **kkt}, {"$addToSet": {"permissions": perm}})
            db.settings.update_one({"key": "roles_version", **kkt}, {"$inc": {"value": 1}}, upsert=True)
            time.sleep(3)


def test_without_p5_permission_account_figures_only(admin_headers):
    with account_only_login() as h:
        assert requests.get(f"{API}/powerful/meta", headers=h, timeout=60).json()["account_only"] is True
        r = _fin1(h)
        assert r["account_only"] and '"p5"' not in json.dumps(r) and r["months"] is None
        t = r["totals"]
        assert t["received"] == t["account"] + t["other_received"] and t["flat_received"] == t["account"]
        assert r["ties_ok"] and all(x["a"] is None for x in r["ties"][:2])  # tied server-side, full figures never sent
        full = _fin1(admin_headers)["totals"]
        assert t["received"] < full["received"] and t["billed"] < full["billed"]
        d = requests.post(
            f"{API}/powerful/fin/FIN-1/drill", json={"filters": {}, "by": "all"}, headers=h, timeout=60
        ).json()
        assert '"p5"' not in json.dumps(d)


def test_jewels_stay_unique_inside_a_project_when_the_company_has_more_than_12_towers(monkeypatch):
    """a1a: towers that sort before the seeded Tower A/B/C (e.g. "Own-T…") must not take their seed jewels."""
    import asyncio
    import os

    from motor.motor_asyncio import AsyncIOMotorClient

    from services import jewels

    cid, raw = "a1a-jewel-co", _db()
    projects = [
        {"id": "a1a-p-big", "code": "BIG", "company_id": cid},
        {"id": "a1a-p-sgh", "code": "SGH", "company_id": cid},
    ]
    blocks = [
        {"id": f"a1a-b{i}", "name": f"Block {i:02d}", "project_id": "a1a-p-big", "company_id": cid} for i in range(12)
    ]
    blocks += [{"id": f"a1a-o{i}", "name": f"Own-T{i}", "project_id": "a1a-p-sgh", "company_id": cid} for i in range(7)]
    blocks += [{"id": f"a1a-s{x}", "name": f"Tower {x}", "project_id": "a1a-p-sgh", "company_id": cid} for x in "ABC"]
    blocks += [{"id": "a1a-t", "name": "tscheck Tower", "project_id": "a1a-p-sgh", "company_id": cid}]
    try:
        p0 = raw.projects.find_one({}, {"_id": 0})  # real documents pass the collection validators
        b0 = raw.blocks.find_one({}, {"_id": 0})
        raw.projects.insert_many([{**p0, **p} for p in projects])
        raw.blocks.insert_many([{**b0, "position": 0, "code": b["id"], **b} for b in blocks])
        cli = AsyncIOMotorClient(os.environ["MONGO_URL"])
        monkeypatch.setattr(jewels, "db", cli[TEST_DB])
        got = asyncio.run(jewels.assignments(cid))["tower"]
        cli.close()
        sgh = [got[b["id"]] for b in blocks if b["project_id"] == "a1a-p-sgh"]
        assert len(set(sgh)) == len(sgh) == 11, sgh
        assert [got[f"a1a-s{x}"] for x in "ABC"] == ["Ruby", "Indigo", "Copper"]  # the gallery seeds still win
    finally:
        for c in ("projects", "blocks", "jewel_assignments"):
            raw[c].delete_many({"company_id": cid})
