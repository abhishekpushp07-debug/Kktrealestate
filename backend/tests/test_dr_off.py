"""DR-off: the nightly demo refresh never starts outside a preview process, whatever DEMO_AUTO_REFRESH says."""

import asyncio
from pathlib import Path

import pytest

from routers import demo_refresh as dr

LIVE = ["https://billpe.com", "https://www.billpe.com", "https://kkt-erp.emergent.host", "", "not a url"]


@pytest.mark.parametrize("url", LIVE)
def test_live_or_unknown_address_never_starts(monkeypatch, url):
    monkeypatch.setenv("DEMO_AUTO_REFRESH", "true")
    monkeypatch.setenv("ERP_PUBLIC_URL", url)
    monkeypatch.delenv("DEMO_LOGIN_HOSTS", raising=False)
    assert dr.may_start() is not None


def test_live_never_starts_even_if_demo_hosts_list_it(monkeypatch):
    monkeypatch.setenv("DEMO_AUTO_REFRESH", "true")
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://billpe.com")
    monkeypatch.setenv("DEMO_LOGIN_HOSTS", "billpe.com,*.billpe.com")
    assert dr.may_start() is not None


def test_preview_with_the_switch_on_may_start(monkeypatch):
    monkeypatch.setenv("DEMO_AUTO_REFRESH", "true")
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://hindu-oa2-preview--14w2803g.preview.emergentagent.com")
    assert dr.may_start() is None
    monkeypatch.setenv("DEMO_AUTO_REFRESH", "false")
    assert dr.may_start() is not None


def test_refused_loop_returns_at_once_and_writes_nothing(monkeypatch):
    monkeypatch.setenv("DEMO_AUTO_REFRESH", "true")
    monkeypatch.setenv("ERP_PUBLIC_URL", "https://billpe.com")

    async def boom(*a, **k):
        raise AssertionError("the loop touched the database")

    monkeypatch.setattr(dr, "mark_interrupted", boom)
    monkeypatch.setattr(dr, "demo_marked", boom)
    monkeypatch.setattr(dr, "catch_up", boom)
    asyncio.run(asyncio.wait_for(dr.nightly_loop(), 5))


def test_server_registers_the_loop_only_when_it_may_start():
    src = (Path(__file__).resolve().parents[1] / "server.py").read_text()
    assert "*((demo_refresh.nightly_loop,) if demo_refresh.may_start() is None else ())" in src
    assert src.count("demo_refresh.nightly_loop") == 1
