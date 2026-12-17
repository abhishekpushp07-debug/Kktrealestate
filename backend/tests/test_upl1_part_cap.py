"""UPL1: the owner-app KYC part route gets the 5 MB part limit (the part_size the server answers), matched exactly;
every other path keeps its cap. The early cap reads Content-Length only, before auth: a request under the cap reaches
the route (401 here: no device key), one over it is 413."""

import uuid

import pytest
import requests

from infra import MAX_BODY, PART_BODY, body_limit
from tests.conftest import BASE

APP = "/api/owner-app/v1/sales/customers/c1/kyc/uploads/u1/parts/1"
WEB = "/api/uploads/u1/parts/1"

TABLE = [
    (WEB, PART_BODY),  # the website part route
    (APP, PART_BODY),  # the owner-app KYC part route
    ("/api/owner-app/v1/sales/customers/c1/kyc/uploads/u1/parts/12", PART_BODY),
    ("/api/owner-app/v1/sales/customers/c1/kyc/uploads/u1/parts/x", MAX_BODY),  # not a part number
    ("/api/owner-app/v1/sales/customers/c1/kyc/uploads/u1/parts/1/extra", MAX_BODY),  # an extra segment
    ("/api/owner-app/v1/sales/customers/c1/x/kyc/uploads/u1/parts/1", MAX_BODY),  # an extra segment inside
    ("/api/owner-app/v1/sales/customers/c1/kyc/uploads/u1/complete", MAX_BODY),
    ("/api/owner-app/v1/sales/customers/c1/kyc/upload-url", MAX_BODY),
    ("/api/owner-app/v1/sales/payments", MAX_BODY),
    ("/x/api/owner-app/v1/sales/customers/c1/kyc/uploads/u1/parts/1", MAX_BODY),  # not anchored at the start
]


@pytest.mark.parametrize(("path", "limit"), TABLE)
def test_the_part_limit_goes_to_exactly_the_part_routes(path, limit):
    assert body_limit(path) == limit


def _put(path: str, size: int) -> int:
    body = b"\0" * size  # requests sends a Content-Length; a new unknown key each time (a known-bad one is cached)
    return requests.put(
        BASE + path,
        data=body,
        headers={"Authorization": "Bearer no-such-" + uuid.uuid4().hex, "X-Part-Sha256": "0" * 64},
        timeout=120,
    ).status_code


@pytest.mark.parametrize("size", [3 * 1024 * 1024, 5 * 1024 * 1024])
def test_an_app_part_up_to_5_mb_passes_the_cap(size):
    assert _put(APP, size) != 413  # it reaches the route (no device key: 401)


@pytest.mark.parametrize("path", [APP, WEB])
def test_a_part_over_the_limit_is_413_on_both_paths(path):
    assert _put(path, 5 * 1024 * 1024 + 2048) == 413


def test_any_other_app_write_keeps_the_2_mb_cap():
    st = requests.post(BASE + "/api/owner-app/v1/sales/payments", data=b"\0" * (3 * 1024 * 1024),
                       headers={"Content-Type": "application/json"}, timeout=120).status_code  # fmt: skip
    assert st == 413
