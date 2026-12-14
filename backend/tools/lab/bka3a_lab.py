"""phase-bka3a Q-1457 / Q-1458 / Q-1459 / JRN-885…892 on a scratch copy (tools: /root/ka/tools/bka3a_srv.sh, fake storage only).
Persons on linked phones: owner, sales (create + edit), accounts (view + KYC status, no create). Lab copy writes: PINs, role
ticks, links, the customers / files / audit rows the lab creates, one lock + unlock.
- reads: app search / check-duplicate / get vs the website's for the same person (JRN-885/886);
- Q-1457: 50 varied inputs, created (and then edited) once on the website and once on the app. Twins differ only in
  phone / PAN / Aadhaar (both are unique rules); everything else must be equal: the saved customer (PAN / Aadhaar /
  account numbers decrypted), the API answer, the audit rows (the app's carry after.via = "owner_app"), KYC files;
- Q-1458: 200 replays (sequential + concurrent bursts) → one customer per key; JRN-888 no key / changed body;
- Q-1459: the customer numbers saved during the lab are gap-free and unique (failures mixed in);
- JRN-890 no right, JRN-891 locked, JRN-892 the 31st write in a minute.
python tools/lab/bka3a_lab.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out F.json --part core|kyc|limits"""

import argparse
import hashlib
import json
import random
import re
import sys
import threading
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import V1, Lab, wait

C = V1 + "/sales/customers"
VOLATILE = {"_id", "id", "created_at", "updated_at", "request_id", "user_agent", "ip", "at", "ts", "hash", "prev_hash",
            "seq", "chain_seq", "expires_at", "confirmed_at", "uploaded_at", "deactivated_at", "propagated", "media_verified_at"}  # fmt: skip
R = random.Random(time.time_ns())  # fresh phones / PAN / Aadhaar every run (unique rules on one copy)


def phone() -> str:
    return f"{R.choice('6789')}{R.randrange(10**8, 10**9)}"


def aadhaar_pair() -> tuple[str, str]:
    from services.kyc import verhoeff_generate, verhoeff_valid

    a = verhoeff_generate(f"{R.randrange(2, 10)}{R.randrange(10**9, 10**10)}")
    while True:  # the twin: other first 8 digits, the same last 4 (the same mask)
        b = f"{R.randrange(2, 10)}{R.randrange(10**6, 10**7)}" + a[8:]
        if verhoeff_valid(b) and b != a:
            return a, b


def pan_pair() -> tuple[str, str]:
    up = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    tail = f"{R.randrange(1000, 10000)}{R.choice(up)}"
    a, b = ("".join(R.choice(up) for _ in range(5)) + tail for _ in range(2))
    return a, b  # the same mask XXXXX9999A


def inputs(n=50) -> list[tuple[dict, dict, dict]]:
    """(website body, app body, twin map app value → website value)."""
    out = []
    for i in range(n):
        m, web = {}, {"full_name": f"Lab Twin {i:02d} {R.choice(['Rao', 'Iyer', 'Das', 'Khan', 'Singh'])}"}

        def two(gen, key, into, m=m):
            a, b = gen()
            into[key], m[b] = a, a
            return b

        app = {}
        app["phone"] = two(lambda: (phone(), phone()), "phone", web)
        m["+91" + app["phone"]] = "+91" + web["phone"]
        if i % 2:
            app["pan"] = two(pan_pair, "pan", web)
        if i % 3 == 0:
            app["aadhaar"] = two(aadhaar_pair, "aadhaar", web)
        extra = {}
        if i % 4 == 0:
            extra["email"] = f"twin{i}@example.com"
        if i % 5 == 0:
            extra |= {"dob": f"19{R.randrange(50, 99)}-0{R.randrange(1, 9)}-1{R.randrange(0, 9)}", "gender": "Female"}
        if i % 3 == 1:
            extra["address_current"] = {"line1": f"{i} MG Road", "city": "Patna", "state": "Bihar", "pincode": "800001"}
            extra["permanent_same_as_current"] = bool(i % 2)
        if i % 6 == 2:
            extra["bank"] = {
                "bank_name": "SBI",
                "account_number": f"{R.randrange(10**10, 10**11)}",
                "ifsc": "SBIN0001234",
            }
        if i % 7 == 3:
            extra["nominee"] = {"name": "Nom One", "relation": "Son", "dob": "2001-01-01"}
        cos_w, cos_a = [], []
        for j in range(i % 4):
            cw, ca = {"name": f"Co {i}-{j}", "relation": R.choice(["Spouse", "Father", "Brother"])}, {}
            if j % 2 == 0:
                ca["phone"] = two(lambda: (phone(), phone()), "phone", cw)
                m["+91" + ca["phone"]] = "+91" + cw["phone"]
            if j != 1:
                ca["pan"] = two(pan_pair, "pan", cw)
            if j == 2:
                ca["aadhaar"] = two(aadhaar_pair, "aadhaar", cw)
            cos_w.append(cw)
            cos_a.append({**cw, **ca})
        if cos_w:
            extra["co_applicants"] = cos_w
        if i % 8 == 5:
            extra |= {
                "tags": ["vip", "nri"],
                "notes": "met at expo",
                "preferred_channel": "whatsapp",
                "preferred_language": "hi",
            }
        if i % 9 == 4:
            extra |= {"consent": {"email": True, "whatsapp": False}, "source": "Brochure", "occupation": "Doctor"}
        web |= extra
        out.append((web, {**web, **app, **({"co_applicants": cos_a} if cos_a else {})}, m))
    return out


class Twins(Lab):
    slow: dict = {}

    def app_w(self, m, path, key, body=None, idem=None):
        """An app write; 429 → wait Retry-After and send it again (the app's behaviour), the same key."""
        h = {"Idempotency-Key": idem or uuid.uuid4().hex}
        while True:
            st, js, r = self.call(m, path, key, body, hdr=h)
            if st == 429:
                self.slow[js.get("code")] = self.slow.get(js.get("code"), 0) + 1
                if self.slow[js.get("code")] % 20 == 1:
                    print("429", path[-40:], js, dict(r.headers), flush=True)
            if not wait(r):
                return st, js, r

    def web_w(self, m, path, who, body=None, hdr=None):
        while True:
            st, js, r = self.call(m, path, self.tok[who], body, hdr=hdr)
            if not wait(r):
                return st, js, r


def unseal_all(x, path=""):
    """*_enc → its plaintext (the lab holds the key); pan_hash checked against the plaintext, then dropped."""
    from crypto import decrypt_field
    from services.kyc import secure_hash

    if isinstance(x, list):
        return [unseal_all(v) for v in x]
    if not isinstance(x, dict):
        return x
    out = {}
    for k, v in x.items():
        if k.endswith("_enc") and (v is None or isinstance(v, str)):
            out[k[:-4] + "_plain"] = decrypt_field(v)
        elif k != "pan_hash":
            out[k] = unseal_all(v)
    if "pan_hash" in x:
        assert x["pan_hash"] == secure_hash(out.get("pan_plain")), "pan_hash ≠ hash(PAN)"
    return out


def norm(x, m: dict):
    if isinstance(x, dict):
        return {k: norm(v, m) for k, v in x.items() if k not in VOLATILE}
    if isinstance(x, list):
        return [norm(v, m) for v in x]
    return m.get(x, x) if isinstance(x, str) else x


def diffs(a, b, path="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        return [
            d
            for k in sorted(set(a) | set(b))
            for d in diffs(a.get(k, "<missing>"), b.get(k, "<missing>"), f"{path}.{k}")
        ]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (p, q) in enumerate(zip(a, b, strict=True)) for d in diffs(p, q, f"{path}[{i}]")]
    return [] if a == b else [f"{path}: {str(a)[:80]} ≠ {str(b)[:80]}"]


def audit(L, cid: str) -> list[dict]:
    return list(L.db.audit_logs.find({"entity_id": cid}, {"_id": 0}).sort([("created_at", 1), ("id", 1)]))


def twin_map(L, w: dict, a: dict, m: dict) -> dict:
    m = dict(m) | {a["id"]: w["id"], a["customer_code"]: w["customer_code"]}
    for cw, ca in zip(w.get("co_applicants") or [], a.get("co_applicants") or [], strict=True):
        m[ca["id"]] = cw["id"]
    return m


def settle(L, wid: str, aid: str) -> tuple[dict, dict]:
    """Both twins once the read models (engagement score, lifecycle stage) have landed just after a save."""
    for _ in range(50):
        w, a = L.db.customers.find_one({"id": wid}, {"_id": 0}), L.db.customers.find_one({"id": aid}, {"_id": 0})
        if set(w) == set(a) and "engagement_score" in w:
            break
        time.sleep(0.2)
    return w, a


def compare(L, wid: str, aid: str, m: dict, wres: dict, ares: dict, n_audit: int) -> list[str]:
    w, a = settle(L, wid, aid)
    m = twin_map(L, w, a, m)
    out = diffs(norm(unseal_all(w), {}), norm(unseal_all(a), m), "customer")
    out += diffs(norm(wres, {}), norm(ares, m), "answer")
    wa, aa = audit(L, wid), audit(L, aid)
    if len(wa) != n_audit or len(aa) != n_audit:
        out.append(f"audit rows {len(wa)} / {len(aa)} (expected {n_audit})")
    for x, y in zip(wa, aa, strict=False):
        if (y.get("after") or {}).get("via") != "owner_app":
            out.append(f"audit {y['action']}: no via=owner_app")
        y = {
            **y,
            "after": {k: v for k, v in (y.get("after") or {}).items() if k != "via"}
            if y.get("after")
            else y.get("after"),
            "changed_fields": [c for c in y.get("changed_fields") or [] if c.get("field") != "via"],  # the app's tag
        }
        x = {**x, "changed_fields": x.get("changed_fields") or []}
        out += diffs(norm(x, {}), norm(y, m), f"audit.{x['action']}")
    return out


def edit_of(i: int, doc: dict) -> dict:
    e = [{"notes": f"edited {i}"}, {"email": f"e{i}@example.com", "occupation": "Engineer"},
         {"address_current": {"line1": "2 Park St", "city": "Kolkata", "state": "WB", "pincode": "700016"}},
         {"tags": ["edited"]}, {"co_applicants": [{"id": c["id"], "name": c["name"] + " Jr", "relation": c.get("relation")}
                                                  for c in doc.get("co_applicants") or []]}][i % 5]  # fmt: skip
    return {**e, "version": doc["version"]}


def codes_since(L, start: str) -> list[str]:
    return [c["customer_code"] for c in L.db.customers.find({"company_id": L.home, "created_at": {"$gte": start}},
                                                            {"customer_code": 1})]  # fmt: skip


def gap_check(codes: list[str]) -> dict:
    nums = sorted(int(re.search(r"(\d+)$", c).group(1)) for c in codes)
    span = set(range(nums[0], nums[-1] + 1)) if nums else set()
    return {"created": len(nums), "unique": len(set(nums)) == len(nums), "gaps": sorted(span - set(nums))[:20],
            "first": nums[0] if nums else None, "last": nums[-1] if nums else None}  # fmt: skip


def reads(L, keys) -> dict:
    """JRN-885/886 + get: the app's answer = the website's for the same person."""
    rows = list(L.db.customers.find({"company_id": L.home, "is_active": True}, {"full_name": 1, "phone": 1, "id": 1,
                                                                                   "customer_code": 1}).limit(400))  # fmt: skip
    pick = R.sample(rows, 12)
    qs = [r["full_name"].split()[0][:4] for r in pick[:5]] + [r["phone"][-5:] for r in pick[5:9]] + [
        pick[9]["customer_code"], "zzz-none", pick[10]["full_name"]]  # fmt: skip
    res = {"compared": 0, "differences": [], "hits": 0}
    for who, key in keys.items():
        for q in qs:
            for page in (1, 2):
                _, w, _ = L.call("GET", "/api/customers", L.tok[who], params={"search": q, "page": page})
                _, a, _ = L.call("GET", C, key, params={"q": q, "page": page})
                res["compared"] += 1
                res["hits"] += len(w.get("items") or [])
                res["differences"] += [f"{who} search {q!r} p{page} {d}" for d in diffs(w, a)][:3]
        for r in pick:
            for p in ({"phone": r["phone"]}, {"phone": r["phone"], "exclude_id": r["id"]}, {"phone": "9999999999"}):
                _, w, _ = L.call("GET", "/api/customers/check-duplicate", L.tok[who], params=p)
                _, a, _ = L.call("GET", C + "/check-duplicate", key, params=p)
                res["compared"] += 1
                res["differences"] += [f"{who} dup {p} {d}" for d in diffs(w, a)][:3]
            st_w, w, _ = L.call("GET", f"/api/customers/{r['id']}", L.tok[who])
            st_a, a, _ = L.call("GET", f"{C}/{r['id']}", key)
            res["compared"] += 1
            res["differences"] += [f"{who} get {r['id'][:8]} {d}" for d in diffs([st_w, w], [st_a, a])][:3]
    return res


def twins(L, keys, n=50) -> dict:
    res = {"inputs": n, "differences": [], "created": 0, "edited": 0}
    for i, (wb, ab, m) in enumerate(inputs(n)):
        who = "sales" if i % 5 == 4 else "owner"
        st_w, w, _ = L.web_w("POST", "/api/customers", who, wb)
        st_a, a, _ = L.app_w("POST", C, keys[who], ab)
        if (st_w, st_a) != (201, 201):
            res["differences"].append(f"#{i} create {st_w}/{st_a} {str(w)[:120]} {str(a)[:120]}")
            continue
        res["created"] += 1
        d = compare(L, w["id"], a["id"], m, w, a, 1)
        settle(L, w["id"], a["id"])  # each twin is edited in the same settled state
        ew, ea = edit_of(i, w), edit_of(i, a)
        st_w, w2, _ = L.web_w("PATCH", f"/api/customers/{w['id']}", who, ew)
        st_a, a2, _ = L.app_w("PATCH", f"{C}/{a['id']}", keys[who], ea)
        if (st_w, st_a) == (200, 200):
            res["edited"] += 1
            d += compare(L, w["id"], a["id"], m, w2, a2, 2)
        else:
            d.append(f"edit {st_w}/{st_a} {str(w2)[:120]} {str(a2)[:120]}")
        res["differences"] += [f"#{i} {x}" for x in d]
    return res


def failures(L, keys) -> dict:
    """Mixed failures for Q-1459 + JRN-888 + JRN-890 (nothing written by any)."""
    out, before = {}, L.db.customers.count_documents({})
    one = L.db.customers.find_one({"company_id": L.home, "is_active": True}, {"phone": 1})
    body = {"full_name": "Lab Dup", "phone": one["phone"][-10:]}
    st_w, w, _ = L.web_w("POST", "/api/customers", "owner", body)
    st_a, a, _ = L.app_w("POST", C, keys["owner"], body)
    out["duplicate_phone"] = [st_w, w.get("code"), st_a, a.get("code"), w.get("detail") == a.get("detail")]
    st_w, w, _ = L.web_w("POST", "/api/customers", "owner", {"full_name": "X", "phone": "12"})
    st_a, a, _ = L.app_w("POST", C, keys["owner"], {"full_name": "X", "phone": "12"})
    out["validation"] = [st_w, w.get("code"), st_a, a.get("code"), w.get("errors") == a.get("errors")]
    st, js, _ = L.call("POST", C, keys["owner"], {"full_name": "No Key", "phone": phone()})
    out["no_key"] = [st, js.get("code")]
    k = uuid.uuid4().hex
    first = L.app_w("POST", C, keys["owner"], {"full_name": "Key Once", "phone": phone()}, k)
    st, js, _ = L.app_w("POST", C, keys["owner"], {"full_name": "Key Twice", "phone": phone()}, k)
    out["mismatch"] = [first[0], st, js.get("code")]
    body = {"full_name": "No Right", "phone": phone()}
    st_w, w, _ = L.web_w("POST", "/api/customers", "accounts", body)
    st_a, a, _ = L.app_w("POST", C, keys["accounts"], body)
    out["no_right"] = [st_w, w.get("code"), st_a, a.get("code"), w.get("detail") == a.get("detail")]
    out["written"] = L.db.customers.count_documents({}) - before  # only "Key Once"
    return out


def replays(L, keys, n_keys=20, per=10) -> dict:
    """Q-1458: 20 keys × 10 sends = 200: half one by one, half as a concurrent burst of the same key."""
    before, made, statuses = L.db.customers.count_documents({}), [], {}
    for i in range(n_keys):
        k, body = uuid.uuid4().hex, {"full_name": f"Replay {i:02d}", "phone": phone()}
        answers = []
        if i % 2:
            threads = [threading.Thread(target=lambda a=answers, b=body, k=k: a.append(L.app_w("POST", C, keys["owner"], b, k)[:2]))
                       for _ in range(per)]  # fmt: skip
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        else:
            answers = [L.app_w("POST", C, keys["owner"], body, k)[:2] for _ in range(per)]
        ids = {js.get("id") for st, js in answers if st == 201}
        made.append(len(ids))
        for st, js in answers:
            statuses[f"{st} {js.get('code', '')}".strip()] = statuses.get(f"{st} {js.get('code', '')}".strip(), 0) + 1
    return {"sends": n_keys * per, "keys": n_keys, "customers_per_key": made, "statuses": statuses,
            "extra_customers": L.db.customers.count_documents({}) - before - n_keys}  # fmt: skip


def rate(L, key) -> dict:
    """JRN-892: an empty minute first, then 31 creates from one link."""
    time.sleep(61)
    got = []
    for i in range(31):
        st, js, r = L.call("POST", C, key, {"full_name": f"Rate {i:02d}", "phone": phone()},
                           hdr={"Idempotency-Key": uuid.uuid4().hex})  # fmt: skip
        got.append([st, js.get("code"), r.headers.get("Retry-After")])
    return {"first_30": sorted({g[0] for g in got[:30]}), "31st": got[30]}


def lock(L, key) -> dict:
    """JRN-891 (lab copy only): the lock code at the staff sign-in locks the company → a create answers 409."""
    import os

    lk, ul = "482915", "7391046285"
    st, js, _ = L.call(
        "POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"}
    )
    tok = js["access_token"]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call("PUT", "/api/emergency-lock", tok, {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": lk,
                                                   "unlock_code": ul})  # fmt: skip
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": lk})
    time.sleep(3)
    before = L.db.customers.count_documents({})
    st, js, _ = L.call(
        "POST", C, key, {"full_name": "Locked", "phone": phone()}, hdr={"Idempotency-Key": uuid.uuid4().hex}
    )
    written = L.db.customers.count_documents({}) - before
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": ul})
    time.sleep(3)
    return {"locked": [st, js.get("code")], "written": written}


def pdf(salt: str) -> bytes:
    return b"%PDF-1.4\n" + salt.encode() + b"x" * 400


def upload(L, who_or_key, cust: str, co: str, kind: str, data: bytes, app: bool) -> tuple[int, dict]:
    """The website's own upload sequence (ResumableUpload.jsx) or the app's: sign → (PUT) → confirm, or the server
    path init → parts → complete when sign answers mode "server"."""
    import requests

    meta = {"filename": "pan.pdf", "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "kind": kind}
    if app:
        k = who_or_key
        st, s, _ = L.app_w("POST", f"{C}/{cust}/kyc/upload-url", k, {**meta, "co_applicant_id": co})
    else:
        body = {**meta, "entity_type": "co_applicant", "entity_id": co, "customer_id": cust}
        st, s, _ = L.web_w("POST", "/api/media/uploads/sign", who_or_key, body)
    if st != 201:
        return st, s
    if s["mode"] in ("signed", "done"):
        if s["mode"] == "signed":
            r = requests.put(s["signed_url"], data=data, headers={"Content-Type": s["content_type"]}, timeout=60)
            assert r.status_code in (200, 201), r.text[:200]
        if app:
            return L.app_w("POST", f"{C}/{cust}/kyc/uploads/{s['upload_id']}/confirm", k)[:2]
        return L.web_w("POST", f"/api/media/uploads/{s['upload_id']}/confirm", who_or_key)[:2]
    assert s["mode"] == "server", s
    hdr = {"X-Part-Sha256": hashlib.sha256(data).hexdigest(), "Content-Type": "application/octet-stream"}
    if app:
        st, u, _ = L.app_w("POST", f"{C}/{cust}/kyc/uploads", k, {**meta, "co_applicant_id": co})
        if st != 201:
            return st, u
        while True:
            r = L.s.put(f"{L.B}{C}/{cust}/kyc/uploads/{u['id']}/parts/1", data=data, timeout=60,
                        headers={**hdr, "Authorization": "Bearer " + k, "Idempotency-Key": uuid.uuid4().hex})  # fmt: skip
            if not wait(r):
                break
        assert r.status_code == 200, r.text[:200]
        return L.app_w("POST", f"{C}/{cust}/kyc/uploads/{u['id']}/complete", k)[:2]
    st, u, _ = L.web_w("POST", "/api/uploads/init", who_or_key, {k2: v for k2, v in body.items() if k2 != "sha256"})
    r = L.s.put(f"{L.B}/api/uploads/{u['id']}/parts/1", data=data, headers={**hdr, "Authorization": "Bearer " + L.tok[who_or_key]},
                timeout=60)  # fmt: skip
    assert r.status_code == 200, r.text[:200]
    return L.web_w("POST", f"/api/uploads/{u['id']}/complete", who_or_key)[:2]


def kyc(L, keys, mode: str, n=6) -> dict:
    """JRN-889 + Q-1457 (KYC part): twins with co-applicants, the same KYC kinds on the website and the app."""
    res = {"mode": mode, "twins": 0, "files": 0, "differences": [], "plain_pan_in_db": 0}
    done = 0
    for i, (wb, ab, m) in enumerate(inputs(60)):
        if done >= n or not wb.get("co_applicants"):
            continue
        wb, ab = (
            {**wb, "full_name": wb["full_name"] + f" K{mode[0]}"},
            {**ab, "full_name": ab["full_name"] + f" K{mode[0]}"},
        )
        wb, ab, m = fresh(wb, ab)  # fresh unique values per mode (the twins of `core` already hold these numbers)
        st_w, w, _ = L.web_w("POST", "/api/customers", "owner", wb)
        st_a, a, _ = L.app_w("POST", C, keys["owner"], ab)
        if (st_w, st_a) != (201, 201):
            res["differences"].append(f"#{i} create {st_w}/{st_a} {str(w)[:150]} {str(a)[:150]}")
            continue
        done += 1
        mm = twin_map(L, w, a, m)
        for j, (cw, ca) in enumerate(zip(w["co_applicants"], a["co_applicants"], strict=True)):
            kind = ("kyc_pan", "kyc_aadhaar", "kyc_other")[j % 3]
            sw = upload(L, "owner", w["id"], cw["id"], kind, pdf(f"w{mode}{i}{j}"), False)
            sa = upload(L, keys["owner"], a["id"], ca["id"], kind, pdf(f"a{mode}{i}{j}"), True)
            if (sw[0], sa[0]) != (201, 201):
                res["differences"].append(f"#{i} co{j} upload {sw[0]}/{sa[0]} {str(sw[1])[:150]} {str(sa[1])[:150]}")
                continue
            res["files"] += 1
            fw, fa = settled(L, sw[1]["id"]), settled(L, sa[1]["id"])
            mm |= {fa["id"]: fw["id"]}
            fm = mm | {fa["sha256"]: fw["sha256"], fa["storage_key"]: fw["storage_key"]}
            res["differences"] += [f"#{i} co{j} file {d}" for d in diffs(norm(fw, {}), norm(fa, fm))]
            res["differences"] += [f"#{i} co{j} answer {d}" for d in diffs(norm(sw[1], {}), norm(sa[1], fm))
                                   if "url" not in d]  # fmt: skip
            aw = list(L.db.audit_logs.find({"action": "kyc.upload", "entity_id": cw["id"]}, {"_id": 0}))
            aa = list(L.db.audit_logs.find({"action": "kyc.upload", "entity_id": ca["id"]}, {"_id": 0}))
            if len(aw) != 1 or len(aa) != 1 or (aa[0].get("after") or {}).get("via") != "owner_app":
                res["differences"].append(f"#{i} co{j} kyc.upload rows {len(aw)}/{len(aa)}")
            else:
                y = {**aa[0], "after": {k: v for k, v in aa[0]["after"].items() if k != "via"}}
                res["differences"] += [f"#{i} co{j} audit {d}" for d in diffs(norm(aw[0], {}), norm(y, fm))]
        for g in (
            L.db.customers.find_one({"id": a["id"]}, {"_id": 0}),
            L.db.customers.find_one({"id": w["id"]}, {"_id": 0}),
        ):
            raw = json.dumps(g)
            res["plain_pan_in_db"] += sum(p in raw for p in re.findall(r"[A-Z]{5}[0-9]{4}[A-Z]", json.dumps([wb, ab])))
        res["twins"] += 1
        _, gw, _ = L.call("GET", f"/api/customers/{w['id']}", L.tok["owner"])
        _, ga, _ = L.call("GET", f"{C}/{a['id']}", keys["owner"])
        res["differences"] += [f"#{i} get-after-kyc {d}" for d in diffs(norm(gw, {}), norm(ga, mm))]
    return res


def settled(L, fid: str) -> dict:
    """The files row once the background checksum (media.after_confirm) has finished."""
    for _ in range(100):
        f = L.db.files.find_one({"id": fid}, {"_id": 0})
        if f.get("hash_state") != "verifying" and f.get("variants_state") != "pending":
            return f
        time.sleep(0.2)
    return f


def fresh(wb: dict, ab: dict) -> tuple[dict, dict, dict]:
    """New unique phone / PAN / Aadhaar values for a twin pair (keeps every other field)."""
    m = {}

    def swap(w, a):
        for f, gen in (("phone", lambda: (phone(), phone())), ("pan", pan_pair), ("aadhaar", aadhaar_pair)):
            if f in w:
                x, y = gen()
                w[f], a[f], m[y] = x, y, x
                if f == "phone":
                    m["+91" + y] = "+91" + x

    wb, ab = json.loads(json.dumps(wb)), json.loads(json.dumps(ab))
    swap(wb, ab)
    for cw, ca in zip(wb.get("co_applicants") or [], ab.get("co_applicants") or [], strict=True):
        swap(cw, ca)
    return wb, ab, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--part", required=True, choices=["core", "kyc", "limits"])
    ap.add_argument("--mode", default="routed")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # services.kyc / crypto are imported in-process (unseal, Verhoeff)
    L = Twins(a.base, a.db)
    L.people(("owner", "accounts", "sales"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^(bka3a|dbg)-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )  # lab copy: earlier runs' phones
    keys = {w: L.link(w, f"bka3a-{w}-{a.part}-{a.mode}") for w in ("owner", "sales", "accounts")}
    start, t0, out = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - 5)), time.time(), {}
    if a.part == "core":
        out["reads"] = reads(L, keys)
        out["twins"] = twins(L, keys)
        out["failures"] = failures(L, keys)
        out["replays"] = replays(L, keys)
        out["gap"] = gap_check(codes_since(L, start))
    elif a.part == "kyc":
        out["kyc"] = kyc(L, keys, a.mode)
    else:
        out["rate"] = rate(L, keys["sales"])
        out["lock"] = lock(L, keys["owner"])
        out["gap"] = gap_check(codes_since(L, start))
    since = datetime.fromtimestamp(t0 - 5, UTC)
    out["website_claims_on_app_paths"] = L.db.idempotency_claims.count_documents(
        {"path": {"$regex": "^/api/owner-app/"}, "created_at": {"$gte": since}}
    )
    out["seconds"] = round(time.time() - t0)
    bad = [x for p in ("reads", "twins", "kyc") if p in out for x in out[p]["differences"]]
    out["PASS"] = not bad and _ok(out)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: (v if k in ("PASS", "seconds") else "…") for k, v in out.items()}), bad[:15])


def _ok(o: dict) -> bool:
    ok = o["website_claims_on_app_paths"] == 0
    if f := o.get("failures"):
        ok &= f["duplicate_phone"][:4] == [409, "DUPLICATE_PHONE", 409, "DUPLICATE_PHONE"] and f["duplicate_phone"][4]
        ok &= f["validation"][:4] == [422, "VALIDATION_ERROR", 422, "VALIDATION_ERROR"] and f["validation"][4]
        ok &= f["no_key"] == [428, "IDEMPOTENCY_KEY_REQUIRED"] and f["mismatch"] == [201, 422, "IDEMPOTENCY_MISMATCH"]
        ok &= f["no_right"][:4] == [403, "PERMISSION_DENIED", 403, "PERMISSION_DENIED"] and f["written"] == 1
    if r := o.get("replays"):
        ok &= set(r["customers_per_key"]) == {1} and r["extra_customers"] == 0
    if g := o.get("gap"):
        ok &= g["unique"] and not g["gaps"]
    if r := o.get("rate"):
        ok &= r["first_30"] == [201] and r["31st"][:2] == [429, "SLOW_DOWN"] and bool(r["31st"][2])
    if lk := o.get("lock"):
        ok &= lk == {"locked": [409, "LOCKED"], "written": 0}
    if k := o.get("kyc"):
        ok &= k["files"] > 0 and k["plain_pan_in_db"] == 0
    return bool(ok)


if __name__ == "__main__":
    main()
