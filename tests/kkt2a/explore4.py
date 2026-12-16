import requests

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tests/preview_url.py
from preview_url import preview_base  # noqa: E402

B = preview_base() + "/api"
t = requests.post(
    B + "/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}
).json()["access_token"]
H = {"Authorization": "Bearer " + t}
r = requests.get(
    B + "/bookings", headers=H, params={"q": "Amit Kumar Sinha", "page_size": 5}
).json()
for b in r["items"]:
    print(b["id"], b["booking_number"], b["status"])
