"""Release 8: after the browser revoke (mg-owner-unlinks-phone), the key is dead and the link gone. Read-only."""
import json, os, time, httpx, pytest
B = "http://localhost:8001/api"; OA = B + "/owner-app/v1"
F = "/tmp/r8_session.json"
S = json.load(open(F)) if os.path.exists(F) else {}
LID = "ff133fa7-50c5-47ac-8be5-d0a10a876a79"
pytestmark = pytest.mark.skipif(not S.get("device_key"), reason="no key")

def test_revoked_key_401_and_gone():
    h = {"Authorization": "Bearer " + S["device_key"]}
    seen = []
    for _ in range(5):
        r = httpx.get(OA + "/me", headers=h); seen.append((r.status_code, r.json().get("code")))
        time.sleep(2)
    print("me after revoke", seen)
    assert all(s == (401, "LINK_REVOKED") for s in seen), seen
    t = httpx.post(B + "/auth/staff/login", json={"code": "KK0001", "phone": "9876598001", "pin": "482916"}).json()["access_token"]
    oh = {"Authorization": "Bearer " + t}
    l = httpx.get(B + "/owner-app/admin/links", headers=oh).json()
    assert all(x["id"] != LID for x in l["linked"] + l["pending"]), l
    hist = httpx.get(B + "/history", headers=oh, params={"q": "e2e-r8c", "limit": 20})
    rows = (hist.json().get("items") or []) if hist.status_code == 200 else []
    print("history", hist.status_code, [(x.get("action"), x.get("summary") or x.get("title")) for x in rows][:10])
