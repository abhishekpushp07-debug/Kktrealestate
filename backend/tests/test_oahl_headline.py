"""OA-HL (REQ-1421/1422): the catalog headline comes only from an already-warm report answer of this person."""

import asyncio

import pytest

from routers import owner_app as OA
from services import ttlcache

WU = {"id": "u1", "company_id": "co-oahl-test", "permissions": ["reports.fin.view"], "project_scope": ["*"]}


@pytest.fixture
def quiet(monkeypatch):
    import deps

    async def stamp():
        return "oahl-test-stamp"

    monkeypatch.setattr(ttlcache, "data_stamp", stamp)
    deps._LT_AT["co-oahl-test"] = 1e18  # no load-test refresh (no DB) for the fake company

    async def no_build(*a, **k):
        raise AssertionError("the catalog must never build a report")

    monkeypatch.setattr(OA, "cold_build", no_build)
    monkeypatch.setattr(OA, "viewed", no_build)  # nor write a History row


def _warm(code, head):
    key = f"{OA._prepared_key(code, WU, OA.OR.parse(code, [], {})[0])}|oahl-test-stamp"
    ttlcache.put(key, {"head": head}, 60)
    return key


def test_cold_means_null_and_nothing_is_built(quiet):
    assert asyncio.run(OA.headline("FIN-1", WU, {})) is None
    assert asyncio.run(OA.headline("HISTORY", WU, {})) is None  # no single figure


def test_warm_answer_gives_its_own_figure_and_unit(quiet):
    _warm("FIN-1", {"totals": {"due": 1234500, "deal": 9}})
    _warm("INV-1", {"totals": {"available": 149}})
    assert asyncio.run(OA.headline("FIN-1", WU, {})) == {"key": "totals.due", "value": 1234500, "unit": "money_paise"}
    assert asyncio.run(OA.headline("INV-1", WU, {})) == {"key": "totals.available", "value": 149, "unit": "count"}


def test_another_persons_rights_never_read_this_cache(quiet):
    _warm("FIN-1", {"totals": {"due": 777}})
    other = WU | {"id": "u2", "project_scope": ["p1"]}
    assert asyncio.run(OA.headline("FIN-1", other, {})) is None


def test_every_headline_is_a_figure_with_a_unit():
    assert set(OA.HEADLINE) == set(OA.OR.LIVE) - {"HISTORY"}
    assert {u for _, u in OA.HEADLINE.values()} <= {"money_paise", "count", "percent"}  # OADOC's unit names
    assert not [k for k, _ in OA.HEADLINE.values() if "p5" in k.split(".")[-1]]
