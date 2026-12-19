"""B3-r2 client IP (no app imports, so deps can use it without the deps→utils cycle)."""

import ipaddress
import os

from fastapi import Request

TRUSTED_PROXY_HOPS = int(
    os.environ.get("TRUSTED_PROXY_HOPS") or "2"
)  # B3-r1: entries our ingress appends after the client
CF_NETS = [ipaddress.ip_network(n) for n in (  # https://www.cloudflare.com/ips (2026-11-30)
    "173.245.48.0/20", "103.21.244.0/22", "103.22.200.0/22", "103.31.4.0/22", "141.101.64.0/18", "108.162.192.0/18",
    "190.93.240.0/20", "188.114.96.0/20", "197.234.240.0/22", "198.41.128.0/17", "162.158.0.0/15", "104.16.0.0/13",
    "104.24.0.0/14", "172.64.0.0/13", "131.0.72.0/22", "2400:cb00::/32", "2606:4700::/32", "2803:f800::/32",
    "2405:b500::/32", "2405:8100::/32", "2a06:98c0::/29", "2c0f:f248::/32")]  # fmt: skip
GLB_NETS = [ipaddress.ip_network(n) for n in ("35.191.0.0/16", "130.211.0.0/22", "34.149.9.106/32")]  # Google LB / GFE
IP_STATS = {"cf": 0, "hops": 0, "peer": 0, "proxy_skipped": 0, "last_proxy_ip": None, "last_proxy_at": None}


def _in(ip: str, nets) -> bool:
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(a in n for n in nets if n.version == a.version)


def is_proxy_ip(ip: str) -> bool:
    """B3-r2: an address of Cloudflare or the Google LB is a proxy hop, never a client."""
    return _in(ip, CF_NETS) or _in(ip, GLB_NETS)


def client_ip_info(request: Request) -> tuple[str, str]:
    """B3-r2 → (ip, source). 1) CF-Connecting-IP, only when the hop before our LB really is Cloudflare (Cloudflare
    refuses a client-sent one); 2) the X-Forwarded-For entry our ingress appended, counted from the RIGHT
    ("<client-sent…>, <client>, <Cloudflare edge>, <Google LB>" → hops 2); 3) the TCP peer."""
    peer = request.client.host if request.client else ""
    parts = [p.strip() for p in (request.headers.get("x-forwarded-for") or "").split(",") if p.strip()]
    cf = (request.headers.get("cf-connecting-ip") or "").strip()
    if cf and len(parts) >= 2 and _in(parts[-2], CF_NETS):
        return cf, "cf"
    if TRUSTED_PROXY_HOPS > 0 and len(parts) >= TRUSTED_PROXY_HOPS + 1:
        return parts[-(TRUSTED_PROXY_HOPS + 1)], "hops"
    return peer, "peer"


def client_ip(request: Request) -> str:
    ip, src = client_ip_info(request)
    IP_STATS[src] += 1
    return ip
