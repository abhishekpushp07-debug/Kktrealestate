"""REQ-441 helper: list every visible "cash" word in report JSON (grouped by field) against a running backend."""

import collections
import re
import sys

import requests

sys.path.insert(0, ".")
from tests.conftest import TEST_PASSWORD, session_token  # noqa: E402
from tests.test_p5_rendered import _hits, _v3_keys  # noqa: E402

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8001"
h = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}
hub = requests.get(f"{BASE}/api/reports/v3", headers=h, timeout=60).json()
bad = _hits(hub, "hub")
for k in _v3_keys(hub):
    r = requests.get(f"{BASE}/api/reports/v3/{k}", headers=h, timeout=120)
    if r.status_code == 200:
        bad += _hits(r.json(), k)
    else:
        print("v3", k, r.status_code)
for r in requests.get(f"{BASE}/api/reports", headers=h, timeout=60).json()["items"]:
    x = requests.get(f"{BASE}/api/reports/{r['key']}", headers=h, timeout=120)
    if x.status_code == 200 and "json" in x.headers.get("content-type", ""):
        bad += _hits(x.json(), r["key"])
    else:
        print("v1", r["key"], x.status_code)
c, ex = collections.Counter(), {}
for b in bad:
    p, v = b.split(": ", 1)
    key = (p.split(".")[0], re.sub(r"\[\d+\]", "[]", ".".join(p.split(".")[1:])))
    c[key] += 1
    ex[key] = v
for k, n in sorted(c.items()):
    print(n, k, "|", ex[k])
