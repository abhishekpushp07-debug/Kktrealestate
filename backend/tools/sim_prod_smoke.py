"""Empty-production smoke (tools/sim_prod.sh, empty DB): as the OWNER, every GET screen/report API with no path
parameter, every v3 report + its PDF/Excel export, every Universal report, the Universal run (all sections) and a
PDF + Excel book of every preset — on zero data. Fails on any 5xx, NaN/Infinity in a JSON body, or a failed book.
Usage: python tools/sim_prod_smoke.py <port>"""

import json
import os
import re
import sys
import time

import requests

PORT = sys.argv[1]
A = f"http://127.0.0.1:{PORT}"
B = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "")}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = re.compile(r"/(backups|load-test|docs/technical|audit/archive|reseed|start-fresh|demo-refresh)|/stream|/events")
r = requests.post(A + "/api/auth/login", json={"email": os.environ["OWNER_BOOTSTRAP_EMAIL"],
                                               "password": os.environ["OWNER_BOOTSTRAP_PASSWORD"]}, headers=B)  # fmt: skip
H = {**B, "Authorization": "Bearer " + r.json()["access_token"]}
errors, seen, n = [], {}, 0
BAD_NUM = re.compile(r"\b(NaN|-?Infinity)\b")


def hit(method, path, **kw):
    global n
    n += 1
    try:
        x = requests.request(method, A + path, headers=H, timeout=120, **kw)
    except Exception as e:  # noqa: BLE001
        errors.append(f"{method} {path}: {e}")
        return None
    seen[x.status_code] = seen.get(x.status_code, 0) + 1
    if x.status_code >= 500:
        errors.append(f"{method} {path}: {x.status_code} {x.text[:160]}")
    elif "json" in x.headers.get("content-type", "") and BAD_NUM.search(x.text):
        errors.append(f"{method} {path}: NaN/Infinity in the body")
    return x


def _tiles(o):
    if isinstance(o, dict):
        if "key" in o and "live" in o:
            yield o
        for v in o.values():
            yield from _tiles(v)
    elif isinstance(o, list):
        for v in o:
            yield from _tiles(v)


spec = json.load(open(os.path.join(ROOT, "docs", "openapi", "v1.json")))
for p, ops in sorted(spec["paths"].items()):
    if "get" in ops and "{" not in p and not SKIP.search(p):
        hit("GET", p)
hub = hit("GET", "/api/reports/v3").json()
keys = sorted({t["key"] for t in _tiles(hub) if t.get("live")})
for k in keys:
    hit("GET", f"/api/reports/v3/{k}")
    for ext in ("pdf", "xlsx"):
        x = hit("GET", f"/api/reports/v3/{k}/export.{ext}")
        if x is not None and x.ok and not x.content[:2] in (b"%P", b"PK"):
            errors.append(f"export {k}.{ext}: not a file")
meta = hit("GET", "/api/universal/meta").json()
for rep in meta.get("reports") or []:
    hit("GET", f"/api/universal/reports/{rep['key']}")
hit("POST", "/api/universal/run", json={"preset": "project"})
hit("GET", "/api/universal/hub-figures")
books = 0
for preset in ("finance", "inventory", "project"):
    for fmt in ("pdf", "xlsx"):
        j = hit("POST", "/api/universal/books", json={"preset": preset, "format": fmt}).json()
        for _ in range(90):
            j = requests.get(f"{A}/api/universal/books/{j['id']}", headers=H).json()
            if j.get("status") in ("done", "failed"):
                break
            time.sleep(1)
        f = requests.get(f"{A}/api/universal/books/{j['id']}/file", headers=H) if j.get("status") == "done" else None
        if not f or not f.ok or f.content[:2] not in (b"%P", b"PK"):
            errors.append(f"book {preset}.{fmt}: {j.get('status')} {j.get('error')}")
        else:
            books += 1
print(f"owner smoke on an empty DB: {n} requests, status counts {dict(sorted(seen.items()))}, "
      f"{len(keys)} v3 reports + exports, {books}/6 Universal books")  # fmt: skip
for e in errors:
    print("ERROR", e)
print(f"{len(errors)} errors")
sys.exit(1 if errors else 0)
