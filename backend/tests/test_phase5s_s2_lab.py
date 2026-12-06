"""5S S2 lab: calls, bytes (raw / gzip) and time per screen, the old call set vs the one-call screen, on one server and
one dataset. Run as a test so it gets the private test backend: KKT_S2_LAB_OUT=<md> pytest tests/test_phase5s_s2_lab.py"""

import gzip
import os
import statistics
import time

import pytest
import requests

OUT = os.environ.get("KKT_S2_LAB_OUT")
pytestmark = pytest.mark.skipif(not OUT, reason="lab only (set KKT_S2_LAB_OUT)")


def _screen(base, h, paths, runs=5):
    raw = gz = 0
    times = []
    for i in range(runs):
        t0 = time.perf_counter()
        bodies = [requests.get(f"{base}/api{p}", headers=h, timeout=120) for p in paths]
        times.append((time.perf_counter() - t0) * 1000)
        if i == 0:
            for r in bodies:
                assert r.status_code == 200, (r.url, r.status_code)
                raw += len(r.content)
                gz += len(gzip.compress(r.content, 5))
    return len(paths), raw, gz, times[0], statistics.median(times[1:])


def test_s2_lab(base_url, admin_headers):
    h = admin_headers
    bid = requests.get(f"{base_url}/api/bookings?page_size=1&status=Active", headers=h, timeout=60).json()["items"][0]
    bid = bid["id"]
    screens = {
        "Booking page": (
            [f"/bookings/{bid}", f"/bookings/{bid}/ledger", f"/bookings/{bid}/actions"]
            + [f"/bookings/{bid}/plan-timeline", f"/bookings/{bid}/agreement"],
            [f"/bookings/{bid}/bundle"],
        ),
        "Home": (
            ["/home/bundle?period=month", "/bookings/agreement-desk/list", "/project-loans/reminders/home"]
            + ["/reports/presets"],
            ["/home/bundle?period=fy", "/bookings/agreement-desk/list?counts_only=true"],  # fy: not the 10 s cache
        ),
        "Bookings list (24 tiles)": (
            ["/bookings?status=Active&page_size=24&sort=-booking_date"],
            ["/bookings?status=Active&page_size=24&sort=-booking_date&view=compact"],
        ),
    }
    lines = [
        "| Screen | calls before → after | KB raw before → after | KB gzip before → after | first ms before → after"
        " | warm median ms before → after |",
        "|---|---|---|---|---|---|",
    ]
    for name, (old, new) in screens.items():
        a, b = _screen(base_url, h, old), _screen(base_url, h, new)
        lines.append(
            f"| {name} | {a[0]} → {b[0]} | {a[1] / 1024:.1f} → {b[1] / 1024:.1f} | {a[2] / 1024:.1f} → {b[2] / 1024:.1f}"
            f" | {a[3]:.0f} → {b[3]:.0f} | {a[4]:.0f} → {b[4]:.0f} |"
        )
    with open(OUT, "w") as fh:
        fh.write("\n".join(lines) + "\n")
