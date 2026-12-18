"""URL1 (REQ-1774…1778): the 4 ERP_PUBLIC_URL link builders use the site origin, so a value with a path (the preview's
test slot ends in /login) or a trailing "/" can't break them; https://billpe.com gives 12.2.1's links byte for byte."""

from types import SimpleNamespace

import pytest
from starlette.requests import Request

import routers.messaging as M
import routers.portal as P
import routers.signup as SU
import services.company_signup as CS
import services.messaging.reminders as R
from tests.sample_hosts import PREVIEW_HOST, PREVIEW_URL
from utils import public_url

TOKEN = "d1.1.rem.sig"


class _Coll:
    def __init__(self, doc: dict | None = None):
        self.doc = doc

    async def find_one(self, *a, **k):
        return self.doc

    async def insert_one(self, *a, **k):
        return None


class _Db:
    def __init__(self, **docs):
        self.docs = docs

    def __getattr__(self, name):
        return _Coll(self.docs.get(name))


def _request(host: str = PREVIEW_HOST) -> Request:
    return Request({"type": "http", "method": "GET", "path": "/", "headers": [(b"host", host.encode())],
                    "scheme": "https", "server": (host, 443), "client": ("10.0.0.1", 1), "query_string": b""})  # fmt: skip


async def reminder_link(monkeypatch) -> str:
    async def gen(*a, **k):
        return {"id": "d1", "params": {}, "filename": "r.pdf"}

    monkeypatch.setattr(R, "generate_internal", gen)
    monkeypatch.setattr(R, "_sign", lambda *a: "sig")
    monkeypatch.setattr(R, "time", SimpleNamespace(time=lambda: 1 - 7 * 24 * 3600))
    monkeypatch.setattr(R, "db", _Db())
    _, link = await R._reminder_document({"id": "b1", "company_id": "c1"}, {"id": "u1"}, None)
    return link


async def preview_link(monkeypatch) -> str:
    booking = {"id": "b1", "project_id": "p1", "customer_id": "cu1", "company_id": "c1", "booking_number": "BK-1"}
    monkeypatch.setattr(M, "db", _Db(bookings=booking, customers={}, companies={}, demands=None))
    monkeypatch.setattr(R, "db", _Db())
    monkeypatch.setattr(M, "ensure_project_access", lambda *a: None)

    async def tpl(*a):
        return {"en": {"subject": "s", "body": "{document_link}"}}

    monkeypatch.setattr(M.templates, "get_template", tpl)
    out = await M.preview_template("overdue", "b1", "en", user={"company_id": "c1"})
    return out["ctx"]["document_link"]


async def reset_link(monkeypatch) -> str:
    sent = []

    async def noop(*a, **k):
        return None

    async def send(to, subject, html, kind):
        sent.append(html)

    company = {"id": "c1", "name": "KKT", "owner_user_id": "u1", "status": "Active"}
    monkeypatch.setattr(SU, "enforce_rate_limit", noop)
    monkeypatch.setattr(CS, "db", _Db(companies=company, users={"id": "u1", "verified_email": "o@x.in"}))
    monkeypatch.setattr(CS, "send_email", send)
    monkeypatch.setattr(CS.secrets, "token_urlsafe", lambda n: "TOK")
    await SU.owner_reset(SU.OwnerResetIn(company_code="KKT", phone="9000000001"), _request())
    return sent[0].split('href="')[1].split('"')[0]


async def erp_url(monkeypatch, host: str) -> str | None:
    async def noop(*a, **k):
        return None

    async def home(*a, **k):
        return {"id": "c1"}

    async def site(*a, **k):
        return {}

    monkeypatch.setattr(P.EL, "gone_home", noop)
    monkeypatch.setattr("services.company_home.home_company", home)
    monkeypatch.setattr("routers.cms.get_site", site)
    return (await P.portal_config(_request(host)))["erp_url"]


def _host(value: str | None) -> str:
    return "billpe.com" if "billpe" in (value or "") else PREVIEW_HOST


async def links(monkeypatch, value: str | None) -> dict:
    if value is None:
        monkeypatch.delenv("ERP_PUBLIC_URL", raising=False)
    else:
        monkeypatch.setenv("ERP_PUBLIC_URL", value)
    host = _host(value)
    return {"reminder": await reminder_link(monkeypatch), "preview": await preview_link(monkeypatch),
            "reset": await reset_link(monkeypatch), "erp_url": await erp_url(monkeypatch, host)}  # fmt: skip


def v1221(raw: str | None) -> dict:
    """12.2.1's four formulas, verbatim (reminders.py:87, messaging.py:289, signup.py:90 + company_signup.py:278, and the
    portal.py:118 call of the unchanged utils.public_url with the raw value)."""
    base = raw or f"https://{_host(raw)}/"  # str(request.base_url)
    return {"reminder": f"{raw or ''}/api/docgen/shared/{TOKEN}", "preview": (raw or "") + "/api/docgen/shared/preview",
            "reset": f"{base.rstrip('/')}/owner-reset?t=TOK", "erp_url": public_url(_request(_host(raw)), raw, "/erp")}  # fmt: skip


@pytest.mark.asyncio
async def test_live_value_gives_the_12_2_1_links_byte_for_byte(monkeypatch):
    got = await links(monkeypatch, "https://billpe.com")
    assert got == v1221("https://billpe.com")
    assert got["reminder"] == f"https://billpe.com/api/docgen/shared/{TOKEN}"
    assert got["reset"] == "https://billpe.com/owner-reset?t=TOK" and got["erp_url"] == "https://billpe.com"


@pytest.mark.parametrize(
    "value,origin",
    [
        ("https://billpe.com/", "https://billpe.com"),
        (PREVIEW_URL + "/login", PREVIEW_URL),
        (PREVIEW_URL + "/login/", PREVIEW_URL),
    ],
)  # fmt: skip
@pytest.mark.asyncio
async def test_a_path_or_trailing_slash_never_reaches_the_links(monkeypatch, value, origin):
    got = await links(monkeypatch, value)
    assert got == {"reminder": f"{origin}/api/docgen/shared/{TOKEN}", "preview": f"{origin}/api/docgen/shared/preview",
                   "reset": f"{origin}/owner-reset?t=TOK", "erp_url": origin}  # fmt: skip
    assert not [v for v in got.values() if "/login" in v or "//" in v.split("://", 1)[1]]


@pytest.mark.parametrize("value", [None, "", "billpe.com", "billpe.com/login"])
@pytest.mark.asyncio
async def test_empty_or_schemeless_values_keep_12_2_1_behaviour(monkeypatch, value):
    assert await links(monkeypatch, value) == v1221(value)
