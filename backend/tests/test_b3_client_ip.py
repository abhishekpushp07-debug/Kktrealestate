"""B3-r2: client IP source (CF header / ingress hops / peer) and the proxy-address fail-safe, on simulated chains."""

from types import SimpleNamespace

import pytest

import deps
from utils import IP_STATS, client_ip_info, is_proxy_ip

LB, CF_EDGE, CLIENT = "34.149.9.106", "104.22.64.107", "35.193.209.116"


def info(xff=None, cf=None, peer="10.64.128.6"):
    h = {k: v for k, v in (("x-forwarded-for", xff), ("cf-connecting-ip", cf)) if v}
    return client_ip_info(SimpleNamespace(headers=h, client=SimpleNamespace(host=peer)))


def test_cf_header_used_only_when_the_hop_really_is_cloudflare():
    assert info(f"{CLIENT}, {CF_EDGE}, {LB}", cf="203.0.113.9") == ("203.0.113.9", "cf")
    assert info(f"1.2.3.4, {CLIENT}, 198.51.100.7, {LB}", cf="6.6.6.6") == (CLIENT, "hops")  # not via Cloudflare


def test_cf_absent_uses_the_ingress_hop_from_the_right():
    assert info(f"{CLIENT}, {CF_EDGE}, {LB}") == (CLIENT, "hops")
    assert info(f"1.2.3.4, 5.6.7.8, {CLIENT}, {CF_EDGE}, {LB}") == (CLIENT, "hops")


def test_short_chain_falls_back_to_the_peer():
    assert info("1.2.3.4") == ("10.64.128.6", "peer") and info(None) == ("10.64.128.6", "peer")


def test_proxy_ranges():
    assert is_proxy_ip(CF_EDGE) and is_proxy_ip(LB) and is_proxy_ip("35.191.2.3") and is_proxy_ip("2606:4700::1")
    assert not is_proxy_ip(CLIENT) and not is_proxy_ip("127.0.0.1") and not is_proxy_ip("not-an-ip")


@pytest.mark.asyncio
async def test_proxy_ip_bucket_is_skipped_with_a_warning(monkeypatch):
    monkeypatch.setattr(deps, "_bypass_active", lambda: False)
    before = IP_STATS["proxy_skipped"]
    for _ in range(30):  # far above any limit: a proxy address must never become one shared bucket
        await deps.enforce_rate_limit(f"login:{CF_EDGE}", 1, 60)
        await deps.enforce_rate_limit("public:staffreq:2606:4700::1", 1, 60)
    assert IP_STATS["proxy_skipped"] == before + 60 and IP_STATS["last_proxy_ip"] == "2606:4700::1"
    assert deps._proxy_bucket(f"login:{CLIENT}") is False
