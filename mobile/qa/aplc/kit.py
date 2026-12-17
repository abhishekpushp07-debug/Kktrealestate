"""AP-LC QA helper (read + link plumbing). No secrets in git: logins come from /app/memory/test_credentials.md
(read at run time), the device key lives in /tmp only.
  python kit.py web-login owner|nop5      -> prints nothing, caches the website token in /tmp
  python kit.py link owner|nop5           -> link + approve (as the Owner) + poll, key cached in /tmp
  python kit.py revoke owner|nop5         -> the Owner revokes that link
  python kit.py get <owner-app path> [who]   (a read on /api/owner-app/v1)
  python kit.py web <website path> [who]     (a website read on /api)
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request

BASE = "http://localhost:8001/api"  # the same server the preview URL fronts (its edge blocks scripted agents)
CREDS = open("/app/memory/test_credentials.md").read()


def _who(who: str) -> dict:
    if who == "owner":
        m = re.search(r"KKT Owner staff login.*?company code \*\*(\w+)\*\*, phone \*\*(\d+)\*\*, PIN \*\*(\d+)\*\*", CREDS)
    else:
        m = re.search(r"ZZ App Sales NoP5.*?company \*\*(\w+)\*\*, phone \*\*(\d+)\*\*, PIN \*\*(\d+)\*\*", CREDS)
    return {"code": m.group(1), "phone": m.group(2), "pin": m.group(3)}


def call(method: str, url: str, body=None, token=None, headers=None):
    h = {"Content-Type": "application/json", "Accept": "application/json", **(headers or {})}
    if token:
        h["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw[:1] in (b"{", b"[") else raw), dict(r.headers)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw), dict(e.headers)
        except Exception:
            return e.code, raw.decode(errors="replace"), dict(e.headers)


def _tmp(name: str, val=None):
    p = f"/tmp/aplc_{name}"
    if val is None:
        try:
            return open(p).read().strip()
        except FileNotFoundError:
            return None
    open(p, "w").write(val)
    return val


def web_token(who: str = "owner") -> str:
    t = _tmp(f"web_{who}")
    if t:
        s, _, _ = call("GET", f"{BASE}/auth/me", token=t)
        if s == 200:
            return t
    c = _who(who)
    s, b, _ = call("POST", f"{BASE}/auth/staff/login", {"code": c["code"], "phone": c["phone"], "pin": c["pin"]})
    assert s == 200 and "access_token" in b, (s, b)
    return _tmp(f"web_{who}", b["access_token"])


def link(who: str = "owner") -> str:
    c = _who(who)
    dev = f"aplc-qa-{who}-{int(time.time())}"
    s, b, _ = call("POST", f"{BASE}/owner-app/v1/link",
                   {"company_code": c["code"], "phone": c["phone"], "pin": c["pin"], "device_id": dev, "device_name": f"AP-LC QA {who}"})
    assert s == 200, (s, b)
    poll = b["poll_secret"]
    approve_pending()
    s, b, _ = call("GET", f"{BASE}/owner-app/v1/link", token=poll)
    assert s == 200 and b.get("token"), (s, b)
    return _tmp(f"key_{who}", b["token"])


def approve_pending(device_prefix: str = "AP-LC") -> list:
    ot = web_token("owner")
    done = []
    for x in links():
        if x.get("status") == "pending" and str(x.get("device_name", "")).startswith(device_prefix):
            s2, b2, _ = call("POST", f"{BASE}/owner-app/admin/links/{x['id']}/approve", {}, token=ot)
            done.append((x["id"], s2))
    return done


def links() -> list:
    s, b, _ = call("GET", f"{BASE}/owner-app/admin/links", token=web_token("owner"))
    return [dict(x, status="pending") for x in b["pending"]] + [dict(x, status="linked") for x in b["linked"]]


def revoke_all(prefix: str = "AP-LC") -> list:
    out = []
    for x in links():
        if x.get("status") in ("linked", "approved", "pending") and str(x.get("device_name", "")).startswith(prefix):
            path = "reject" if x["status"] == "pending" else "revoke"
            s, _, _ = call("POST", f"{BASE}/owner-app/admin/links/{x['id']}/{path}", {}, token=web_token("owner"))
            out.append((x["id"], x["status"], s))
    return out


def key(who: str = "owner") -> str:
    return _tmp(f"key_{who}")


def app(method: str, path: str, body=None, who: str = "owner", idem: str | None = None):
    h = {"Idempotency-Key": idem} if idem else None
    return call(method, f"{BASE}/owner-app/v1{path}", body, token=key(who), headers=h)


def unlock(who: str = "owner"):
    return app("POST", "/unlock", {"pin": _who(who)["pin"]}, who)


def web(method: str, path: str, body=None, who: str = "owner"):
    return call(method, f"{BASE}{path}", body, token=web_token(who))


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:]
    if cmd == "web-login":
        web_token(rest[0] if rest else "owner")
        print("ok")
    elif cmd == "link":
        link(rest[0] if rest else "owner")
        print("linked")
    elif cmd == "revoke":
        print(revoke_all())
    elif cmd == "links":
        print(json.dumps([{k: x.get(k) for k in ("id", "status", "device_name", "person")} for x in links()], indent=1))
    elif cmd == "get":
        s, b, _ = app("GET", rest[0], who=rest[1] if len(rest) > 1 else "owner")
        print(s, json.dumps(b, indent=1, default=str)[:20000])
    elif cmd == "web":
        s, b, _ = web("GET", rest[0], who=rest[1] if len(rest) > 1 else "owner")
        print(s, json.dumps(b, indent=1, default=str)[:20000])


def email_token(email: str) -> str:
    pw = re.search(r"password `([^`]+)` for all", CREDS).group(1)
    s, b, _ = call("POST", f"{BASE}/auth/login", {"email": email, "password": pw})
    assert s == 200 and b.get("access_token"), (s, b)
    return b["access_token"]
