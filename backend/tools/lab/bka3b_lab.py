"""phase-bka3b Q-1465 / Q-1466 / JRN-899…904 on a scratch copy (tools: /root/ka/tools/bka3a_srv.sh, fake storage only).
Persons on linked phones: owner (all hold rights + release_any + real status), sales (hold create / release, masked),
accounts (no hold right). Lab copy writes: PINs, links, flat holds / releases / undos, the website's expiry sweep, one
lock + unlock.
- Q-1465: 40 twins, i.e. the same change by the same person on two Available flats, once on the website
  (POST /api/inventory/status | /status/undo) and once on the app. Compared: the flat (status, hold, block, reason,
  version step), the audit rows (the app's carry after.via = "owner_app"), notifications, the answer. Cases: hold
  (reason / Other + note, hold_days / expires_at, for a customer, for another user), release own, release another's
  (with release_any / without → NOT_YOUR_HOLD), undo, expiry (the website's sweep), Booked → LOCKED, already held
  → NO_CHANGE, no right → 403;
- JRN-899: the same key again → the stored answer, one audit row; "already yours" with a new key → 200, not stored;
- Q-1466: 100 races on Available flats through a barrier, 50 phone vs phone and 50 phone vs website → exactly one
  change each, the loser gets the website's refusal (every 4th phone-vs-website race gives the website 50 ms
  less head start, so the app also wins some);
- JRN-903: grid / card / Present after a hold; JRN-904: locked → 409, nothing written.
python tools/lab/bka3b_lab.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out F.json"""

import argparse
import json
import random
import re
import sys
import threading
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import V1, Lab, wait

S = V1 + "/sales"
TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
VOLATILE = {"_id", "id", "created_at", "updated_at", "request_id", "user_agent", "ip", "hash", "prev_hash", "seq",
            "batch_id", "undo_token", "undo_expires_at", "status_changed_at", "propagated", "undo_of", "snapshot",
            "snapshot_before", "snapshot_ctx", "snapshot_timing", "ttl_dt"}  # fmt: skip
R = random.Random(time.time_ns())


class HoldLab(Lab):
    def app(self, path, who, body, idem=None):
        while True:
            st, js, r = self.call(
                "POST", S + path, self.key[who], body, hdr={"Idempotency-Key": idem or uuid.uuid4().hex}
            )
            if not wait(r):
                return st, js, r

    def web(self, path, who, body):
        while True:
            st, js, r = self.call("POST", "/api/inventory" + path, self.tok[who], body)
            if not wait(r):
                return st, js, r


def norm(x, m):
    if isinstance(x, dict):
        if "field" in x and x.get("field") in VOLATILE:
            return None  # a changed_fields entry of a per-change id
        return {k: norm(v, m) for k, v in x.items() if k not in VOLATILE}
    if isinstance(x, list):
        return [y for y in (norm(v, m) for v in x) if y is not None]
    if isinstance(x, datetime):
        return "<ts>"
    if isinstance(x, str):
        if TS.match(x) and x not in m:
            return "<ts>"
        for a, b in m.items():  # flat / block ids and flat numbers inside links and notification texts
            x = x.replace(a, b)
        return x
    return x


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


def flat(L, fid):
    return L.db.flats.find_one({"id": fid}, {"_id": 0})


def rows(L, fid, since):
    a = list(L.db.audit_logs.find({"entity_id": fid, "created_at": {"$gte": since}}, {"_id": 0}).sort("created_at", 1))
    n = list(L.db.notifications.find({"$or": [{"entity_id": fid}, {"link": {"$regex": fid}}, {"data.flat_id": fid}],
                                      "created_at": {"$gte": since}}, {"_id": 0}).sort("created_at", 1))  # fmt: skip
    return a, n


def strip_via(rs: list[dict]) -> tuple[list[dict], int]:
    out, tagged = [], 0
    for y in rs:
        after = y.get("after")
        if isinstance(after, dict) and after.get("via") == "owner_app":
            tagged += 1
            after = {k: v for k, v in after.items() if k != "via"}
        cf = [c for c in y.get("changed_fields") or [] if c.get("field") != "via"]
        out.append({**y, "after": after, "changed_fields": cf})
    return out, tagged


def twin_compare(L, fw, fa, since, wb, ab, m, via=True) -> list[str]:
    w, a = flat(L, fw), flat(L, fa)
    out = diffs(norm({k: w.get(k) for k in ("status", "hold", "block", "status_reason", "status_changed_by")}, {}),
                norm({k: a.get(k) for k in ("status", "hold", "block", "status_reason", "status_changed_by")}, m), "flat")  # fmt: skip
    aw, nw = rows(L, fw, since)
    aa, na = rows(L, fa, since)
    aa, tagged = strip_via(aa)
    aw = [{**x, "changed_fields": [c for c in x.get("changed_fields") or []]} for x in aw]
    if tagged != (len([x for x in aa if isinstance(x.get("after"), dict)]) if via else 0):
        out.append(f"via tag on {tagged}/{len(aa)} app rows")
    out += diffs(norm(aw, {}), norm(aa, m), "audit") if len(aw) == len(aa) else [f"audit rows {len(aw)}/{len(aa)}"]
    out += (
        diffs(norm(nw, {}), norm(na, m), "notifications")
        if len(nw) == len(na)
        else [f"notifications {len(nw)}/{len(na)}"]
    )
    out += diffs(norm(wb, {}), norm(ab, m), "answer")
    return out


def pick_flats(L, n) -> list[dict]:
    q = {"company_id": L.home, "status": "Available", "is_active": True}
    scope = (L.db.users.find_one({"email": "sales@kkt.in"}) or {}).get("project_ids") or []
    if scope:
        q["project_id"] = {"$in": scope}
    fl = list(L.db.flats.find(q, {"_id": 0, "id": 1, "flat_number": 1, "block_id": 1, "version": 1, "status_reason": 1,
                                   "status_changed_by": 1, "status_changed_at": 1}).limit(4000))  # fmt: skip
    R.shuffle(fl)
    groups = {}
    for f in fl:  # twins start from the same state (version, last reason, by whom, ever changed)
        groups.setdefault(
            (f.get("version"), f.get("status_reason"), f.get("status_changed_by"), bool(f.get("status_changed_at"))), []
        ).append(f)
    out = [x for g in groups.values() for x in g[: len(g) // 2 * 2]]
    return out[:n] if len(out) >= n else (out + [f for f in fl if f not in out])[:n]


def fmap(fw, fa) -> dict:
    return {fa["id"]: fw["id"], fa["flat_number"]: fw["flat_number"], fa["block_id"]: fw["block_id"]}


def as_web_answer(st, js, fw):
    """The website's 200 {changed, skipped, summary} ↔ the app's refusal: one comparable shape."""
    if st == 200 and js.get("changed") == [] and js.get("skipped"):
        s = js["skipped"][0]
        return {"refused": 403 if s["code"] == "PERMISSION" else 409, "code": s["code"], "reason": s["reason"]}
    return {"status": st, **js}


def as_app_answer(st, js):
    if st in (403, 409) and js.get("skipped"):
        s = js["skipped"]
        return {"refused": st, "code": s["code"], "reason": s["reason"]}
    return {"status": st, **js}


def exp_in(days=3) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).replace(microsecond=0).isoformat()


def twins(L, n=40) -> dict:
    flats = pick_flats(L, 2 * n + 10)
    reasons = [r["id"] for r in L.db.hold_reasons.find({"company_id": L.home, "is_active": True}, {"id": 1})]
    cust = [c["id"] for c in L.db.customers.find({"company_id": L.home, "is_active": True}, {"id": 1}).limit(50)]
    booked = list(
        L.db.flats.find(
            {"company_id": L.home, "status": "Booked"}, {"_id": 0, "id": 1, "flat_number": 1, "block_id": 1}
        ).limit(2)
    )
    res, cases = {"cases": {}, "differences": []}, []
    for i in range(n):
        fw, fa = flats[2 * i], flats[2 * i + 1]
        kind = ["hold_reason", "hold_other_note", "hold_expires", "hold_for_user", "release_own", "release_any",
                "release_not_yours", "undo", "expiry", "booked", "held_by_other", "no_right"][i % 12]  # fmt: skip
        since = datetime.now(UTC).isoformat()
        who, base = "owner", {"hold_days": 2, "reason_id": R.choice(reasons), "for_customer_id": R.choice(cust)}
        m = fmap(fw, fa)

        def both(path_w, path_a, who, wbody, abody, fw=fw):
            st_w, w, _ = L.web(path_w, who, wbody)
            st_a, a, _ = L.app(path_a, who, abody)
            return as_web_answer(st_w, w, fw), as_app_answer(st_a, a), w, a

        def hold_body(f, b):
            return {"flat_ids": [f["id"]], "status": "Hold", **b}

        if kind.startswith("hold"):
            b = {"hold_reason": base, "hold_other_note": {"note": "client visiting Sunday", "hold_days": 1},
                 "hold_expires": {"reason_id": base["reason_id"], "expires_at": exp_in(5)},
                 "hold_for_user": {**base, "for_user_id": L.uid["sales"]}}[kind]  # fmt: skip
            who = "sales" if i % 24 == 0 else "owner"
            wa, aa, *_ = both("/status", f"/flats/{fa['id']}/hold", who, hold_body(fw, b), b)
        elif kind.startswith("release"):
            holder, rel = {"release_own": ("owner", "owner"), "release_any": ("sales", "owner"),
                           "release_not_yours": ("owner", "sales")}[kind]  # fmt: skip
            for f in (fw, fa):  # the same starting hold on both, through the website
                L.web("/status", holder, hold_body(f, base))
            since = datetime.now(UTC).isoformat()
            wa, aa, *_ = both(
                "/status", f"/flats/{fa['id']}/release", rel, {"flat_ids": [fw["id"]], "status": "Available"}, {}
            )
        elif kind == "undo":
            _, w, _ = L.web("/status", "owner", hold_body(fw, base))
            _, a, _ = L.app(f"/flats/{fa['id']}/hold", "owner", base)
            since = datetime.now(UTC).isoformat()
            wa, aa, *_ = both(
                "/status/undo",
                f"/flats/{fa['id']}/undo",
                "owner",
                {"token": w["undo_token"]},
                {"token": a["undo_token"]},
            )
        elif kind == "expiry":
            L.web("/status", "owner", hold_body(fw, base))
            L.app(f"/flats/{fa['id']}/hold", "owner", base)
            past = (datetime.now(UTC) - timedelta(minutes=1)).isoformat()
            L.db.flats.update_many({"id": {"$in": [fw["id"], fa["id"]]}}, {"$set": {"hold.expires_at": past}})
            since = datetime.now(UTC).isoformat()
            st, js, _ = L.web("/holds/expire-sweep", "owner", {})
            wa = aa = {"sweep": st}
        elif kind == "booked":
            fw, fa = booked[0], booked[1]
            m = fmap(fw, fa)
            wa, aa, *_ = both("/status", f"/flats/{fa['id']}/hold", "owner", hold_body(fw, base), base)
        elif kind == "held_by_other":
            for f in (fw, fa):
                L.web("/status", "owner", hold_body(f, base))
            since = datetime.now(UTC).isoformat()
            wa, aa, *_ = both("/status", f"/flats/{fa['id']}/hold", "sales", hold_body(fw, base), base)
        else:
            st_w, w, _ = L.call("POST", "/api/inventory/status", L.tok["accounts"], hold_body(fw, base))
            st_a, a, _ = L.app(f"/flats/{fa['id']}/hold", "accounts", base)
            wa, aa = (
                {"status": st_w, "code": w.get("code"), "detail": w.get("detail")},
                {"status": st_a, "code": a.get("code"), "detail": a.get("detail")},
            )
        time.sleep(0.3)  # the audit / notification fan-out lands
        res["cases"][kind] = res["cases"].get(kind, 0) + 1
        if kind == "booked":  # two different booked flats: each unchanged, the same refusal
            d = [] if wa == aa else [f"answer {wa} ≠ {aa}"]
            d += [
                f"{x['flat_number']} changed"
                for x in (fw, fa)
                if L.db.audit_logs.count_documents({"entity_id": x["id"], "created_at": {"$gte": since}})
            ]
        else:
            d = twin_compare(L, fw["id"], fa["id"], since, wa, aa, m, via=kind != "expiry")
        res["differences"] += [f"#{i} {kind} {x}" for x in d]
        cases.append(kind)
    return res


def replay(L) -> dict:
    """JRN-899: the same key twice → the same answer, one change; then 'already yours' with a new key → 200, not kept."""
    f = pick_flats(L, 1)[0]
    reason = L.db.hold_reasons.find_one({"company_id": L.home, "is_active": True})["id"]
    cust = L.db.customers.find_one({"company_id": L.home, "is_active": True})["id"]
    b, k = {"reason_id": reason, "for_customer_id": cust, "hold_days": 1}, uuid.uuid4().hex
    since = datetime.now(UTC).isoformat()
    a1 = L.app(f"/flats/{f['id']}/hold", "owner", b, k)
    a2 = L.app(f"/flats/{f['id']}/hold", "owner", b, k)
    k3 = uuid.uuid4().hex
    a3 = L.app(f"/flats/{f['id']}/hold", "owner", b, k3)
    kept = L.db.owner_app_idempotency.count_documents({"key": k3})
    other = L.app(f"/flats/{f['id']}/hold", "owner", {**b, "for_customer_id": None})  # same person, another customer
    q = {"entity_id": f["id"], "action": "flat.held", "created_at": {"$gte": since}}
    audits, row = L.db.audit_logs.count_documents(q), L.db.audit_logs.find_one(q)
    return {"first": a1[0], "replay": [a2[0], a2[2].headers.get("Idempotent-Replay"), a2[1] == a1[1]],
            "already_yours": [a3[0], a3[1].get("status"), kept], "other_customer": [other[0], other[1].get("code")],
            "hold_audit_rows": audits, "via": (row or {}).get("after", {}).get("via")}  # fmt: skip


def web_hold(L, f, b, lag):
    time.sleep(lag)
    return L.web("/status", "owner", {"flat_ids": [f["id"]], "status": "Hold", **b})[:2]


def races(L, n=100) -> dict:
    pool = pick_flats(L, 20)  # each raced 5 times; the Owner releases it on the website between races
    reason = L.db.hold_reasons.find_one({"company_id": L.home, "is_active": True})["id"]
    b = {"reason_id": reason, "hold_days": 1}
    out = {"races": 0, "one_winner": 0, "losers": {}, "bad": []}
    for i in range(n):
        f = pool[i % len(pool)]
        bar, got = threading.Barrier(2), {}

        def go(name, fn, bar=bar, got=got):
            bar.wait()
            got[name] = fn()

        if i % 2 == 0:
            p = [("owner", lambda f=f: L.app(f"/flats/{f['id']}/hold", "owner", b)[:2]),
                 ("sales", lambda f=f: L.app(f"/flats/{f['id']}/hold", "sales", b)[:2])]  # fmt: skip
        else:
            p = [("app", lambda f=f: L.app(f"/flats/{f['id']}/hold", "sales", b)[:2]),
                 ("web", lambda f=f, lag=0.05 * (i % 4 == 3): web_hold(L, f, b, lag))]  # fmt: skip
        t_race = datetime.now(UTC).isoformat()
        ts = [threading.Thread(target=go, args=x) for x in p]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        won = [k for k, (st, js) in got.items() if st == 200 and (js.get("changed") or [None])[0] is not None]
        lost = {
            k: (st, js.get("code") or ((js.get("skipped") or [{}])[0]).get("code"))
            for k, (st, js) in got.items()
            if k not in won
        }
        holds = L.db.audit_logs.count_documents(
            {"entity_id": f["id"], "action": "flat.held", "created_at": {"$gte": t_race}}
        )
        out["races"] += 1
        if len(won) == 1 and holds == 1 and flat(L, f["id"])["status"] == "Hold":
            out["one_winner"] += 1
        else:
            out["bad"].append([f["flat_number"], won, lost, holds])
        for v in lost.values():
            out["losers"][f"{v[0]} {v[1]}"] = out["losers"].get(f"{v[0]} {v[1]}", 0) + 1
        L.web("/status", "owner", {"flat_ids": [f["id"]], "status": "Available"})
    return out


def find(x, fid):
    if isinstance(x, dict):
        if x.get("id") == fid:
            return x
        x = list(x.values())
    if isinstance(x, list):
        for v in x:
            if (got := find(v, fid)) is not None:
                return got
    return None


HOLDY = {"hold", "detail", "for_customer_id", "for_user_id", "expires_at", "status_reason", "reason", "real_status"}


def keys(x) -> set:
    if isinstance(x, dict):
        return set(x) | {k for v in x.values() for k in keys(v)}
    return {k for v in x for k in keys(v)} if isinstance(x, list) else set()


def views(L) -> dict:
    """JRN-903: after an owner hold, the grid / card show it (masked for sales), Present shows no hold detail."""
    f = pick_flats(L, 1)[0]
    reason = L.db.hold_reasons.find_one({"company_id": L.home, "is_active": True})["id"]
    L.app(f"/flats/{f['id']}/hold", "owner", {"reason_id": reason, "hold_days": 1})
    out = {}
    for who in ("owner", "sales"):
        cell, cur = None, 0
        while cell is None and cur is not None:
            _, g, _ = L.call("GET", f"{S}/towers/{f['block_id']}/grid", L.key[who], params={"floor_cursor": cur})
            cell, cur = find(g.get("floors"), f["id"]), g.get("next_floor_cursor")
        _, c, _ = L.call("GET", f"{S}/flats/{f['id']}/card", L.key[who])
        _, h, _ = L.call("GET", f"{S}/flats/{f['id']}/hold", L.key[who])
        _, p, _ = L.call("GET", f"{S}/flats/{f['id']}/present", L.key[who])
        _, wc, _ = L.call("GET", f"/api/inventory/flat-card/{f['id']}", L.tok[who])
        out[who] = {"grid": (cell or {}).get("status"), "card": c.get("status"), "card_detail": bool(c.get("detail")),
                    "hold_route": h == {k: wc.get(k) for k in ("id", "flat_number", "status", "version", "detail")},
                    "present_status": p.get("status"), "present_has_hold": bool(HOLDY & keys(p))}  # fmt: skip
    return out


def lock(L) -> dict:
    import os

    lk, ul = "482915", "7391046285"
    st, js, _ = L.call(
        "POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"}
    )
    tok = js["access_token"]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call(
            "PUT",
            "/api/emergency-lock",
            tok,
            {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": lk, "unlock_code": ul},
        )
    f = pick_flats(L, 1)[0]
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": lk})
    time.sleep(3)
    v = flat(L, f["id"])["version"]
    st, js, _ = L.call("POST", f"{S}/flats/{f['id']}/hold", L.key["owner"], {"hold_days": 1, "note": "locked try"},
                       hdr={"Idempotency-Key": uuid.uuid4().hex})  # fmt: skip
    after = flat(L, f["id"])
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": ul})
    time.sleep(3)
    return {"locked": [st, js.get("code")], "unchanged": after["version"] == v and after["status"] == "Available"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = HoldLab(a.base, a.db)
    L.db.users.update_many(
        {"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}}
    )  # lab copy: other labs' phones
    L.people(("owner", "accounts", "sales"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^bka3b-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    L.key = {w: L.link(w, f"bka3b-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner", "sales", "accounts")}
    L.uid = {w: L.user(w)["id"] for w in ("owner", "sales")}
    t0, out = time.time(), {}
    out["twins"] = twins(L)
    out["replay"] = replay(L)
    out["races"] = races(L)
    out["views"] = views(L)
    out["lock"] = lock(L)
    since = datetime.fromtimestamp(t0 - 5, UTC)
    out["website_claims_on_app_paths"] = L.db.idempotency_claims.count_documents(
        {"path": {"$regex": "^/api/owner-app/"}, "created_at": {"$gte": since}}
    )
    out["seconds"] = round(time.time() - t0)
    r, v = out["replay"], out["views"]
    ok = not out["twins"]["differences"] and out["races"]["one_winner"] == out["races"]["races"] == 100
    ok &= r["first"] == 200 and r["replay"][:3] == [200, "true", True] and r["already_yours"] == [200, "Hold", 0]
    ok &= r["other_customer"] == [409, "NO_CHANGE"] and r["hold_audit_rows"] == 1 and r["via"] == "owner_app"
    ok &= v["owner"]["card_detail"] and not v["sales"]["card_detail"] and all(x["hold_route"] for x in v.values())
    ok &= not any(x["present_has_hold"] for x in v.values()) and out["lock"] == {
        "locked": [409, "LOCKED"],
        "unchanged": True,
    }
    out["PASS"] = bool(ok and out["website_claims_on_app_paths"] == 0)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"PASS": out["PASS"], "seconds": out["seconds"], "cases": out["twins"]["cases"], "races": out["races"]["one_winner"],
                      "losers": out["races"]["losers"], "replay": r, "views": v, "lock": out["lock"]}), out["twins"]["differences"][:15])  # fmt: skip


if __name__ == "__main__":
    main()
