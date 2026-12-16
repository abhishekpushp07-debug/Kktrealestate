"""Phase 3D JRN-342/343/344: bills raised for the tscheck-3d-8IWE bookings created in the browser Day-1 run.
Read-only: asserts on the tester project's own bookings (ids recorded from the browser run)."""
import httpx

API = "http://localhost:8001/api"
PROJECT = "68f143ec-df22-4d41-bd58-25038b4f0614"  # tscheck-3d-8IWE-Project (created by d3-s2)
BK_A = "f087bba5-4948-4f57-b36e-43053123479d"  # BK-2627-3328, plan CLP-A
BK_B = "91b712ae-118b-42f7-b85e-17c3feceffd6"  # BK-2627-3329, plan CLP-B (Casting on booking)


def _demands():
    tok = httpx.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}).json()
    tok = tok.get("access_token") or tok.get("token")
    r = httpx.get(f"{API}/payments/demands", params={"project_id": PROJECT, "page_size": 50},
                  headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    assert r.status_code == 200, r.text[:300]
    return r.json()["items"]


def test_booking_stage_billed_at_booking_and_casting_cumulative():
    items = [d for d in _demands() if not d.get("voided")]
    a = sorted([d for d in items if d["booking_id"] == BK_A], key=lambda d: d["installment_seq"])
    b = sorted([d for d in items if d["booking_id"] == BK_B], key=lambda d: d["installment_seq"])
    # booking stage on both: P5 6 L + Account 4 L
    for rows in (a, b):
        bk = [d for d in rows if d["installment_name"].endswith("Olive booking")]
        assert len(bk) == 1
        assert bk[0]["cash_demand"] == 600000 and bk[0]["account_demand"] == 400000
    # each booking has exactly one Casting bill (B at booking, A on stage) — no double bill
    for rows in (a, b):
        c = [d for d in rows if d["installment_name"].endswith("Casting")]
        assert len(c) == 1
        assert c[0]["cash_demand"] == 3000000 and c[0]["cumulative_percent"] == 40.0
