# 3D3: receipt PDF title shows official number (F3D-3) + bills of the new booking vs wizard preview (F3D-1)
import io, requests
from pypdf import PdfReader

BASE = (
    open("/app/frontend/.env")
    .read()
    .split("REACT_APP_BACKEND_URL=")[1]
    .split()[0]
    .rstrip("/")
)
s = requests.Session()
r = s.post(
    f"{BASE}/api/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}
)
tok = r.json().get("token") or r.json().get("access_token")
s.headers["Authorization"] = f"Bearer {tok}"
import json

ids = json.load(open("/tmp/3d2_pay_ids"))
print("PAY IDS", ids)
for pid in ids:
    r = s.get(f"{BASE}/api/payments/{pid}/receipt.pdf")
    print(pid, r.status_code, r.headers.get("content-type"), len(r.content))
    if r.status_code != 200:
        print(r.text[:300])
        continue
    txt = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(r.content)).pages)
    lines = [
        l for l in txt.splitlines() if "No." in l or "Document no" in l or "₹" in l
    ][:8]
    print("  LINES:", lines)
    print("  rupee drawn:", "₹" in txt)
bid = open("/tmp/3d3_booking_url").read().rstrip("/").split("/")[-1]
for path in (f"/api/bookings/{bid}/schedule",):
    r = s.get(BASE + path)
    print(path, r.status_code)
    d = r.json()
    items = d.get("items", d) if isinstance(d, dict) else d
    for it in items if isinstance(items, list) else []:
        print(
            "  ",
            it.get("seq") or it.get("demand_number"),
            it.get("name"),
            it.get("cash_expected", it.get("cash_demand_paise")),
            it.get("account_expected", it.get("account_demand_paise")),
            it.get("status"),
            it.get("demand_number"),
        )
