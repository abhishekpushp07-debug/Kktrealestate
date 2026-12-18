# APP-TRACK-1 read-only API checks (no writes). Device-key routes are exercised by the browser checks apt1..apt8.
import httpx

BASE = "http://localhost:8001/api"
OA = BASE + "/owner-app/v1"
BK_3377 = "cca79a37-4c35-41af-a6bc-f5010577fceb"


def test_health_release_12(api):
    r = httpx.get(f"{BASE}/health", timeout=30)
    assert r.status_code == 200
    v = tuple(int(x) for x in r.json()["version"].split("."))
    assert v >= (12, 0, 1), r.json()["version"]


def test_owner_app_sales_routes_refuse_without_device_key():
    for method, path, body in [
        ("GET", "/sales/bookings", None),
        ("POST", "/sales/bookings/breakdown-preview", {"flat_id": "x", "agreement_value": 1}),
        ("POST", "/sales/payments/allocation-preview", {"booking_id": BK_3377, "amount": 1}),
        ("GET", "/books/kinds", None),
    ]:
        r = httpx.request(method, OA + path, json=body, timeout=30)
        assert r.status_code == 401, (path, r.status_code, r.text[:200])
        assert "Traceback" not in r.text


def test_website_bookings_active_count_and_sort(api):
    # Website list the app mirrors: GET /api/bookings?status=Active&sort=-booking_date (Bookings.jsx default)
    a = api.get("/bookings", params={"status": "Active", "page_size": 10, "sort": "-booking_date"})
    assert a.status_code == 200
    d = a.json()
    assert d["status_counts"]["Active"] == d["total"]
    dates = [b["booking_date"] for b in d["items"]]
    # A sort by -booking_date must give non-increasing dates on the first page.
    assert dates == sorted(dates, reverse=True), list(zip([b["booking_number"] for b in d["items"]], dates))


def test_website_booking_3377_detail_readable(api):
    # BK-2627-3377 was cancelled by design on 2026-12-16 (AP-PY pocket); check it reads, whatever its status.
    r = api.get(f"/bookings/{BK_3377}")
    assert r.status_code == 200
    b = r.json().get("booking", r.json())
    assert b["status"] in ("Active", "Cancelled") and b["booking_date"] == "2026-12-16"
