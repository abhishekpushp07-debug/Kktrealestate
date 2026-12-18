# 3D1 item 10 (PDF): held line in allotment / cost-sheet PDF schedule for the tscheck-3d1 booking
import io, sys, requests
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
bid = (
    open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/3d1_booking_url_OLV-301")
    .read()
    .strip()
    .rstrip("/")
    .split("/")[-1]
)
r = s.get(f"{BASE}/api/bookings/{bid}/schedule")
d = r.json()
print(
    "SCHEDULE API",
    r.status_code,
    "held_until_agreement:",
    d.get("held_until_agreement"),
    d.get("held_until_agreement_paise"),
)
for path in ("allotment.pdf", "cost-sheet.pdf", "statement.pdf"):
    r = s.get(f"{BASE}/api/bookings/{bid}/{path}")
    print(path, r.status_code, r.headers.get("content-type"), len(r.content))
    if r.status_code != 200:
        print(r.text[:300])
        continue
    txt = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(r.content)).pages)
    hl = [l for l in txt.splitlines() if "held until agreement" in l]
    print("  HELD LINES:", hl)
    i = txt.find("held until")
    if i > 0:
        print("  CTX:", txt[max(0, i - 300) : i + 120].replace("\n", " / "))
