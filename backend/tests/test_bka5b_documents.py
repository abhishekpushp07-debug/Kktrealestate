"""Phase BKA5b (P13): booking documents on the owner app. Route-level rules: a linked phone on every route, the website
route's own right per kind, no file without the right, 5 MB refusal. The lab (tools/lab/bka5b_lab.py) proves the same
PDFs as the website per person (text + pages, P5 scan), the file link binding, the lock, share and speed."""

import asyncio
import inspect

import pytest
import requests

from core.errors import ApiError
from routers import docgen as DG
from routers import owner_app_documents as D
from routers import pdfs as PDF
from routers import waivers as WV
from tests.test_a3_status import API

S = "/owner-app/v1/sales"
ROUTES = [("POST", S + "/documents/request"), ("GET", S + "/documents/file/f1"), ("GET", S + "/documents/register"),
          ("POST", S + "/documents/d1/share")]  # fmt: skip
WEBSITE = {"receipt": PDF.receipt_pdf, "demand_letter": PDF.demand_letter_pdf, "statement": PDF.statement_pdf,
           "cost_sheet": PDF.cost_sheet_pdf, "allotment": PDF.allotment_pdf, "register": DG.download,
           "credit_note": WV.credit_note_pdf}  # BKA-LIFE L2  # fmt: skip


@pytest.mark.parametrize("m,path", ROUTES)
def test_every_document_route_needs_a_linked_phone(m, path):
    r = requests.request(m, f"{API}{path}", json={}, timeout=30)
    assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED"


@pytest.mark.parametrize("kind", list(D.KINDS))
def test_each_kind_takes_the_website_routes_own_right(kind):
    dep = inspect.signature(WEBSITE[kind]).parameters["user"].default.dependency
    assert D.KINDS[kind][0] == dep.perm_code, (kind, dep.perm_code)  # the right deps.require recorded on the route


def _req(kind, monkeypatch, size=10, perms=None):
    called = []

    async def handler(ids, user):
        called.append(ids)
        from fastapi import Response

        return Response(b"x" * size, media_type="application/pdf")

    monkeypatch.setitem(D.KINDS, kind, (D.KINDS[kind][0], D.KINDS[kind][1], handler))
    wu = {"id": "u1", "company_id": "co1", "permissions": perms if perms is not None else [D.KINDS[kind][0]]}
    body = D.DocumentIn(kind=kind, booking_id="b1", payment_id="p1", demand_id="d1", doc_id="g1")
    monkeypatch.setattr(D, "web_user", lambda u: u)
    return asyncio.run(D.request_document(body, None, d=({"id": "l1", "company_id": "co1"}, wu))), called


def test_without_the_right_no_file_and_the_website_403(monkeypatch):
    with pytest.raises(ApiError) as e:
        _req("statement", monkeypatch, perms=["sales.booking.export"])
    assert (e.value.status_code, e.value.code) == (403, "PERMISSION_DENIED")


def test_over_5_mb_is_too_large_and_never_cut(monkeypatch):
    async def no_store(*a, **k):
        raise AssertionError("stored a file over 5 MB")

    monkeypatch.setattr(D.db.oa_doc_files, "insert_one", no_store)
    with pytest.raises(ApiError) as e:
        _req("allotment", monkeypatch, size=D.MAX_BYTES + 1)
    assert (e.value.status_code, e.value.code) == (413, "TOO_LARGE") and e.value.extra["bytes"] == D.MAX_BYTES + 1


def test_the_file_link_lives_120_s_and_is_bound_to_the_link_and_company():
    assert D.LIFE.total_seconds() == 120 and D.MAX_BYTES == 5 * 1024 * 1024
    src = inspect.getsource(D.document_file)
    assert all(k in src for k in ('"company_id": link["company_id"]', '"link_id": link["id"]', '"expires_at_dt"'))
