"""MC3 isolation proof (REQ-1042…1057, Q-204…206) — one command, plain report + coverage.
Signs in as each company (KKT + the tscheck companies A and B, plus one A staff login), then for every ordered pair:
 1. every OpenAPI GET route (lists, details, exports, files, signed URLs, search/palette, history, sign-in history,
    reports) — id routes get the OTHER company's ids; any other company's id / number / name / phone / email /
    unique amount / file name in a < 400 answer = leak;
 2. every id-taking write route (PUT/PATCH/DELETE/POST: update, delete, actions, file ops) with the other company's
    ids — must never answer 2xx, and per-company digests (every row of every collection) must be identical before
    and after the whole write attack;
 3. report caches A → B → A (A's answers identical, B's carry nothing of A);
 4. background jobs triggered per company on this server's DB, then every row's references (booking / customer /
    flat / project / lead / payment / demand ids) must belong to the row's own company;
 5. numbering independent per company; suspend B → B signed out, A untouched → reactivate; platform-only 403s.
python tools/isolation_proof.py --base http://localhost:8001 --a TS7101:9876571001:582913 --b TS7202:9876572002:582913
  [--staff TS7101:9710100001:605918] [--kkt admin@kkt.in] [--db <name>] --out memory/qa/phaseMC3/proof"""

import argparse
import asyncio
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

import httpx
from pymongo import MongoClient

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
sys.path.insert(0, str(BACKEND / "tools" / "lab"))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env", override=False)
LOOP = asyncio.new_event_loop()  # one loop: motor clients bind to it
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
PARAM = re.compile(r"\{([^}]+)\}")
# not company data: the public pre-sign-in page, sign-up, the public website/portal (home company only), demo tools
EXCLUDED = {"/api/auth/login-options": "public sign-in page of this deployment", "/api/signup": "public sign-up",
            "/api/public/": "public website (home company only)", "/api/portal/": "customer portal (home company only)",
            "/api/auth/logout": "ends the caller's own session", "/api/auth/refresh": "own session",
            "/api/admin/load-test": "lab load tool (platform-only)", "/api/admin/demo-refresh": "demo tool (platform-only)",
            "/api/admin/reseed": "platform-only destructive", "/api/admin/start-fresh": "platform-only destructive",
            "/api/admin/backup": "platform-only", "/api/media/": "platform-only storage tools"}  # fmt: skip
VOLATILE = {"updated_at", "last_seen_at", "last_login_at", "computed_at", "refreshed_at", "accessed_at", "hits", "ttl_dt",
            "expires_dt", "last_activity_at", "read_at", "seen_at", "version_seen"}  # fmt: skip
SKIP_COLLS = ("login_events", "signup_requests", "request_metrics", "rate_limits", "idempotency", "job_runs", "cache", "ttl", "metrics",
              "notifications", "audit_logs", "refresh_tokens", "read_", "dashboard", "trends", "stamps", "events",
              "outbox", "scope_", "leases", "locks", "counters", "jewel", "search_", "report_")  # fmt: skip
REFS = ("booking_id", "customer_id", "flat_id", "project_id", "block_id", "lead_id", "payment_id", "demand_id")


def excluded(path):
    return next((why for p, why in EXCLUDED.items() if path.startswith(p)), None)


class Who:
    def __init__(self, label, cid, headers):
        self.label, self.cid, self.h = label, cid, headers


def sign_in(base, db, spec):
    code, phone, pin = spec.split(":")
    r = httpx.post(f"{base}/api/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, timeout=60)
    r.raise_for_status()
    return Who(code + (":staff" if not r.json()["user"].get("is_company_owner") else ""),
               db.companies.find_one({"company_code": code})["id"],
               {"Authorization": f"Bearer {r.json()['access_token']}"})  # fmt: skip


def footprint(db, cid):
    """Everything that identifies this company's data in an answer."""
    ids, words = {cid}, set()
    for name in db.list_collection_names():
        if name.startswith("system.") or name == "companies":
            continue
        for d in db[name].find({"company_id": cid}, {"_id": 0}).limit(20000):
            if isinstance(d.get("id"), str):
                ids.add(d["id"])
            for k in ("booking_number", "receipt_number", "lead_number", "customer_code", "demand_number",
                      "full_name", "phone", "email", "file_name", "original_name", "filename", "pin_phone"):  # fmt: skip
                v = d.get(k)
                if isinstance(v, str) and len(v) >= 6 and "@phone-login.local" not in v:
                    words.add(v)
            if name == "payments" and isinstance(d.get("amount"), float) and d["amount"] % 1:
                words.add(f"{d['amount']:.2f}")  # the seeder's company-unique paise amounts
    words.add((db.companies.find_one({"id": cid}) or {}).get("name") or "")
    return ids, {w for w in words if w}


def samples(db, cid):
    out = {}
    for name in db.list_collection_names():
        d = db[name].find_one({"company_id": cid, "id": {"$type": "string"}}, {"_id": 0, "id": 1})
        if d:
            out[name] = d["id"]
    return out


def pick(param, smp):
    p = param.lower().replace("_id", "").replace("id", "")
    for cand in (p + "s", p, p + "es", p.rstrip("y") + "ies", p.replace("_", "") + "s"):
        if cand in smp:
            return smp[cand]
    alias = {"item": "flats", "row": "audit_logs", "file": "files", "doc": "documents", "request": "staff_requests",
             "visit": "site_visits", "slot": "parking_slots", "role": "roles", "user": "users", "member": "users",
             "account": "customers", "tower": "blocks", "plan": "payment_plans", "entity": "bookings"}  # fmt: skip
    for k, c in alias.items():
        if k in p and c in smp:
            return smp[c]
    return smp.get("bookings") or next(iter(smp.values()))


def fill(path, smp):
    return PARAM.sub(lambda m: pick(m.group(1), smp), path)


OWN_NUMBER = ("/settings/numbering/preview",)  # shows the caller's own next number, which can equal another company's


def leak(text, url, ids, words):
    if OWN_NUMBER[0] in url:
        words = ()
    found = (set(UUID.findall(text)) & ids) - set(UUID.findall(url))
    hit = {w for w in words if w in text and w not in url}
    return sorted(found)[:5], sorted(hit)[:5]


def digest(db, cid):
    out = {}
    for name in sorted(db.list_collection_names()):
        if name.startswith("system.") or any(s in name for s in SKIP_COLLS):
            continue
        rows = {}  # row → hash, in a stable order (settings rows carry a key, not an id)
        for d in db[name].find({"company_id": cid}):
            if name == "settings" and d.get("key") in JOB_SETTINGS:
                continue
            k = str(d.get("id") or d.get("key") or d["_id"])
            body = {f: v for f, v in d.items() if f not in VOLATILE and f != "_id"}
            rows[k] = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16]
        out[name] = rows
    return out


# written only by the server's own per-company background loops (no route writes them; see services/alerts.py,
# integrity_heal.py, server._integrity), so they can move during the attack window on a busy server
JOB_SETTINGS = {"alerts_notified", "integrity_last_report", "integrity_last_heal"}


def digest_diff(before, after):
    """Collection → the rows (id / settings key) that changed, appeared or went."""
    out = {}
    for name in sorted(set(before) | set(after)):
        b, a = before.get(name, {}), after.get(name, {})
        if moved := sorted(k for k in set(b) | set(a) if b.get(k) != a.get(k)):
            out[name] = moved[:10]
    return out


def read_pass(c, paths, me, other, smp, ids, words, rep):
    for path, ops in paths.items():
        if "get" not in ops:
            continue
        rep["get_total"] += 1
        if why := excluded(path):
            rep["excluded"][path] = why
            continue
        url = fill(path, smp) if "{" in path else path
        try:
            r = c.get(url.removeprefix("/api"), headers=me.h)
        except httpx.HTTPError as e:
            rep["errors"].append({"url": url, "error": type(e).__name__})
            continue
        rep["get_done"].add(path)
        rep["status"][str(r.status_code)] += 1
        if r.status_code >= 500:
            rep["errors"].append({"as": me.label, "url": url, "status": r.status_code})
        if r.status_code < 400:
            i, w = leak(r.text, url, ids, words)
            if i or w:
                rep["leaks"].append({"as": me.label, "of": other, "url": url, "ids": i, "words": w})
        # search / palette / filters: the other company's name as the search text, its ids as every *_id filter
        qp = [x["name"] for x in ops["get"].get("parameters", []) if x.get("in") == "query"]
        params = {n: smp["_probe"] for n in qp if n in ("q", "search", "query", "term", "name")}
        params |= {n: pick(n, smp) for n in qp if n.endswith("_id")}
        if not params:
            continue
        try:
            r = c.get(url.removeprefix("/api"), headers=me.h, params=params)
        except httpx.HTTPError as e:
            rep["errors"].append({"url": url, "error": type(e).__name__})
            continue
        rep["filter_calls"] = rep.get("filter_calls", 0) + 1
        if r.status_code >= 500:
            rep["errors"].append({"as": me.label, "url": url, "params": params, "status": r.status_code})
        if r.status_code < 400:
            i, w = leak(r.text, url + "?" + "&".join(f"{k}={v}" for k, v in params.items()), ids, words)
            if i or w:
                rep["leaks"].append({"as": me.label, "of": other, "url": url, "params": params, "ids": i, "words": w})


SCHEMAS: dict = {}


def body_for(op, smp, depth=0):
    """A body that passes validation (required fields only, from the OpenAPI schema) so the request reaches the
    ownership check instead of stopping at a 422; ids in it point at the other company too."""

    def make(sch, name="", d=0):
        if "$ref" in sch:
            sch = SCHEMAS.get(sch["$ref"].split("/")[-1], {})
        if "anyOf" in sch:
            sch = next((x for x in sch["anyOf"] if x.get("type") != "null"), {})
        if "enum" in sch:
            return sch["enum"][0]
        t = sch.get("type")
        if t == "object" or "properties" in sch:
            if d > 3:
                return {}
            return {k: make(v, k, d + 1) for k, v in sch.get("properties", {}).items() if k in sch.get("required", [])}
        if t == "array":
            return [make(sch.get("items", {}), name, d + 1)] if sch.get("minItems") else []
        if t in ("integer", "number"):
            return max(1, sch.get("minimum", 1))
        if t == "boolean":
            return False
        if name.endswith("_id"):
            return pick(name, smp)
        if "date" in name:
            return "2026-04-01"
        return "x" * max(1, sch.get("minLength", 1))

    sch = (((op.get("requestBody") or {}).get("content") or {}).get("application/json") or {}).get("schema")
    return make(sch) if sch else None


BUSINESS_422 = {"P5_MISSING": {"p5": 0}}  # WPF: POST /flat-cost/{flat}/price-like previews answer 422 to an empty body


def _code(r) -> str | None:
    try:
        return (r.json() or {}).get("code")
    except ValueError:
        return None


def write_pass(c, paths, me, other, smp, rep):
    for path, ops in paths.items():
        if "{" not in path or excluded(path):
            continue
        for m in ("put", "patch", "delete", "post"):
            if m not in ops:
                continue
            rep["write_total"] += 1
            url = fill(path, smp)
            try:
                r = c.request(m.upper(), url.removeprefix("/api"), headers={**me.h, "Idempotency-Key": os.urandom(8).hex()},
                              json={} if m != "delete" else None)  # fmt: skip
            except httpx.HTTPError as e:
                rep["errors"].append({"url": url, "error": type(e).__name__})
                continue
            b = {}
            if r.status_code == 422 and m != "delete" and (b := body_for(ops[m], smp)) not in (None, {}):
                try:
                    r = c.request(m.upper(), url.removeprefix("/api"), json=b,
                                  headers={**me.h, "Idempotency-Key": os.urandom(8).hex()})  # fmt: skip
                    rep["write_retried"] = rep.get("write_retried", 0) + 1
                except httpx.HTTPError:
                    pass
            if r.status_code == 422 and m != "delete" and (fill_in := BUSINESS_422.get(_code(r))):
                try:  # WPF: a business 422 (valid schema, missing value) must not hide a route from the ownership check
                    r = c.request(m.upper(), url.removeprefix("/api"), json={**(b or {}), **fill_in},
                                  headers={**me.h, "Idempotency-Key": os.urandom(8).hex()})  # fmt: skip
                    rep["write_retried"] = rep.get("write_retried", 0) + 1
                except httpx.HTTPError:
                    pass
            rep["write_done"] += 1
            rep["write_status"][str(r.status_code)] += 1
            if r.status_code < 300 and any(n.endswith("id") for n in re.findall(r"{(\w+)}", path)):
                rep["write_2xx"].append({"as": me.label, "of": other, "method": m, "url": url, "body": r.text[:160]})


async def run_jobs(cids):
    """Background jobs, once per company, exactly as the leader runs them."""
    from core import company_scope as cs
    from routers.notifications import overdue_demand_job
    from services import alerts, read_models
    from services import inventory as inv

    done = []
    for cid in cids:
        with cs.use_company(cid, "mc3.isolation_proof.jobs"):
            for name, fn in (("hold_expiry", inv.expire_holds), ("alerts", alerts.evaluate_and_notify),
                             ("overdue_demands", overdue_demand_job), ("read_models", read_models.recompute_all),
                             ("dashboards", read_models.refresh_dashboards)):  # fmt: skip
                try:
                    await fn()
                    done.append(f"{cid[:8]}:{name}")
                except Exception as e:  # noqa: BLE001
                    done.append(f"{cid[:8]}:{name}:ERROR {type(e).__name__}: {str(e)[:120]}")
    return done


def ownership(db, cids):
    """Every row's references point at rows of its own company (job output included)."""
    owner = {}
    for coll in ("bookings", "customers", "flats", "projects", "blocks", "leads", "payments", "demands"):
        for d in db[coll].find({}, {"_id": 0, "id": 1, "company_id": 1}):
            owner[d.get("id")] = d.get("company_id")
    bad, checked = [], 0
    for name in db.list_collection_names():
        if name.startswith("system."):
            continue
        for d in db[name].find(
            {"company_id": {"$in": cids}}, {"_id": 0, "id": 1, "company_id": 1, **dict.fromkeys(REFS, 1)}
        ):
            for k in REFS:
                v = d.get(k)
                if isinstance(v, str) and v in owner:
                    checked += 1
                    if owner[v] != d["company_id"]:
                        bad.append({"collection": name, "row": d.get("id"), "ref": k, "row_company": d["company_id"][:8],
                                    "ref_company": (owner[v] or "")[:8]})  # fmt: skip
    return checked, bad[:50]


def numbering(db, cid):
    out = {}
    for coll, f in (("bookings", "booking_number"), ("payments", "receipt_number")):
        nums = sorted(int(m.group(1)) for d in db[coll].find({"company_id": cid}, {f: 1})
                      if isinstance(d.get(f), str) and (m := re.search(r"(\d+)$", d[f])))  # fmt: skip
        out[coll] = {
            "first": nums[0] if nums else None,
            "count": len(nums),
            "gapless": nums == list(range(1, len(nums) + 1)),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--staff")
    ap.add_argument("--kkt", default="admin@kkt.in")
    ap.add_argument("--db", default=os.environ.get("DB_NAME"))
    ap.add_argument("--no-jobs", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--oa-keys", help="OA2: JSON {owner, accounts} owner-app device keys of two KKT people (lab copy)")
    x = ap.parse_args()
    from tools._env import bind_db

    bind_db(x.db)  # in-process jobs and the session mint use the same database as --db (never another)
    db = MongoClient(os.environ["MONGO_URL"])[x.db]
    base = x.base.rstrip("/")
    home = db.platform_settings.find_one({"key": "home_company_id"})["value"]
    r = httpx.post(f"{base}/api/auth/login", json={"email": x.kkt, "password": os.environ["TEST_PASSWORD"]}, timeout=60)
    r.raise_for_status()
    kkt = Who("KKT", home, {"Authorization": f"Bearer {r.json()['access_token']}"})
    A, B = sign_in(base, db, x.a), sign_in(base, db, x.b)
    people = [kkt, A, B] + ([sign_in(base, db, x.staff)] if x.staff else [])
    cos = {w.cid: w.label.split(":")[0] for w in (kkt, A, B)}
    spec = httpx.get(f"{base}/api/openapi.json", timeout=60).json()
    paths = spec["paths"]
    SCHEMAS.update(spec.get("components", {}).get("schemas", {}))
    raw = {cid: footprint(db, cid) for cid in cos}
    # numbers restart per company (BK-2627-0001 exists in every company): a word only counts if it is not also ours
    fp = {cid: (ids, words - set().union(*(raw[o][1] for o in cos if o != cid))) for cid, (ids, words) in raw.items()}
    smp = {cid: samples(db, cid) for cid in cos}
    for cid in cos:  # the search text: one of the company's customer names
        smp[cid]["_probe"] = (db.customers.find_one({"company_id": cid}, {"name": 1}) or {}).get("name") or cos[cid]
    # an id a company itself typed into a request (an earlier attack run) is echoed back in its own history: not a leak
    echoed = {cid: set(db.audit_logs.distinct("entity_id", {"company_id": cid})) for cid in cos}
    rep = {"get_total": 0, "get_done": set(), "excluded": {}, "status": Counter(), "leaks": [], "errors": [],
           "write_total": 0, "write_done": 0, "write_status": Counter(), "write_2xx": []}  # fmt: skip
    with httpx.Client(base_url=base + "/api", timeout=180, headers={"x-rate-limit-bypass": bypass_token()}) as c:
        for me in people:
            for cid, label in cos.items():
                if cid == me.cid:
                    continue
                ids, words = fp[cid]
                read_pass(c, paths, me, label, smp[cid], ids - echoed[me.cid], words, rep)
        changed = {}
        for cid, label in cos.items():  # one target at a time: only the others write, so any change in it is theirs
            before = digest(db, cid)
            for me in people:
                if cid != me.cid:
                    write_pass(c, paths, me, label, smp[cid], rep)
            after = digest(db, cid)
            changed[label] = digest_diff(before, after)
        # report caches A -> B -> A
        rpt = [p for p in paths if p.startswith(("/api/reports/", "/api/powerful/", "/api/dashboard")) and "{" not in p
               and "get" in paths[p]][:40]  # fmt: skip
        first = {p: c.get(p.removeprefix("/api"), headers=A.h).text for p in rpt}
        a_ids = fp[A.cid][0] - echoed[B.cid]
        b_leaks = [p for p in rpt if any(leak(c.get(p.removeprefix("/api"), headers=B.h).text, p, a_ids, fp[A.cid][1]))]
        third = {p: c.get(p.removeprefix("/api"), headers=A.h).text for p in rpt}
        cache = {
            "routes": len(rpt),
            "a_changed": [p for p in rpt if _norm(first[p]) != _norm(third[p])],
            "b_saw_a": b_leaks,
        }
        from mc1d_identity import diff as leaf_diff

        cache["a_diff"] = leaf_diff({p: json.loads(_norm(first[p])) for p in cache["a_changed"]},
                                    {p: json.loads(_norm(third[p])) for p in cache["a_changed"]})  # fmt: skip
        oa = owner_app_aba(c, json.loads(Path(x.oa_keys).read_text()), A, B) if x.oa_keys else None
        jobs = [] if x.no_jobs else LOOP.run_until_complete(run_jobs(list(cos)))
        checked, bad = ownership(db, list(cos))
        links = own_links(c, db, people)
        susp = suspend_check(c, db, home, A, B)
        plat = {
            p: c.get(p, headers=A.h).status_code
            for p in ("/admin/backups", "/admin/ops", "/admin/scope", "/platform/companies")
        }
    gets = [p for p, o in paths.items() if "get" in o]
    rep["get_total"] = len(gets)
    rep["get_done"] = len(rep["get_done"])
    cov_get = rep["get_done"] / max(1, len(gets) - len(rep["excluded"]))
    cov_w = rep["write_done"] / max(1, rep["write_total"])
    res = {**rep, "status": dict(rep["status"]), "write_status": dict(rep["write_status"]),
           "coverage": {"get_routes": f"{cov_get:.0%}", "id_write_routes": f"{cov_w:.0%}"},
           "digests_changed": changed, "cache_a_b_a": cache, "jobs": jobs,
           "ownership": {"references_checked": checked, "cross_company": bad},
           "numbering": {cos[c_]: numbering(db, c_) for c_ in cos if c_ != home}, "suspend": susp,
           "platform_only_as_A": plat, "own_links": links, "companies": cos, "owner_app_cache": oa}  # fmt: skip
    res["PASS"] = (not res["leaks"] and not res["write_2xx"] and not any(changed.values()) and not bad
                   and not cache["a_changed"] and not cache["b_saw_a"] and not [e for e in rep["errors"] if e.get("status")]
                   and susp.get("ok") and links["ok"] and all(v == 403 for v in plat.values())
                   and not [j for j in jobs if "ERROR" in j] and (oa is None or oa["ok"]))  # fmt: skip
    out = Path(x.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".json").write_text(json.dumps(res, indent=1, default=str))
    out.with_suffix(".md").write_text(plain(res))
    print(plain(res))
    sys.exit(0 if res["PASS"] else 1)


OA_P5 = re.compile(r"p5|cash", re.IGNORECASE)


def _keys(x) -> set:
    if isinstance(x, dict):
        return set(x) | {k for v in x.values() for k in _keys(v)}
    return {k for v in x for k in _keys(v)} if isinstance(x, list) else set()


def owner_app_aba(c, keys, A, B):
    """OA2 (Q-245): the owner-app answer cache, person A → person B → person A for every live report and level: A gets
    the same facts both times, the P5-less person never gets a P5 key (no answer of A's), and other companies' sessions
    get 404 on every owner-app report route."""
    from services.owner_app_reports import LEVELS

    out, ok = {"calls": 0, "a_changed": [], "b_p5_keys": [], "b_is_a": [], "other_company": {}}, True
    ha, hb = ({"Authorization": "Bearer " + keys[w]} for w in ("owner", "accounts"))
    for code, levels in LEVELS.items():
        for lv in levels:
            q = {"level": lv, **({"from_date": "2026-10-01", "to_date": "2026-10-31"} if code == "FIN-2" else {})}
            a1, b, a2 = (c.get(f"/owner-app/v1/reports/{code.lower()}", params=q, headers=h) for h in (ha, hb, ha))
            out["calls"] += 3
            if not (a1.status_code == a2.status_code == 200 and _norm(a1.text) == _norm(a2.text)):
                out["a_changed"].append((code, lv, a1.status_code, a2.status_code))
            if b.status_code == 200 and (bad := {k for k in _keys(b.json()) if OA_P5.search(k)}):
                out["b_p5_keys"].append((code, lv, sorted(bad)))
            if b.status_code == 200 and "p5" in _keys(a1.json()) and _norm(b.text) == _norm(a1.text):
                out["b_is_a"].append((code, lv))
    for who in (A, B):
        out["other_company"][who.label] = sorted({c.get(p, headers=who.h).status_code for p in
                                                  ("/owner-app/v1/catalog", "/owner-app/v1/reports/fin-1", "/owner-app/admin/report-health")})  # fmt: skip
    ok = not (out["a_changed"] or out["b_p5_keys"] or out["b_is_a"]) and all(
        v == [404] for v in out["other_company"].values()
    )
    return out | {"ok": ok}


def bypass_token():
    """The rate-limit bypass (test-only, process env of the server) so 1,900 refused writes are not just 429s."""
    if t := os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN"):
        return t
    import subprocess

    pid = subprocess.run(["pgrep", "-f", "uvicorn.*8001"], capture_output=True, text=True).stdout.split()[:1]
    env = Path(f"/proc/{pid[0]}/environ").read_bytes().split(b"\0") if pid else []
    return next((e.split(b"=", 1)[1].decode() for e in env if e.startswith(b"LOGIN_RATE_LIMIT_BYPASS_TOKEN=")), "")


CLOCK_KEYS = {
    "greeting_date",
    "generated_at",
    "computed_at",
    "as_of_time",
    "request_id",
    "took_ms",
    "server_time",
    "now",
    "age_s",
}


def _norm(t):
    """Same answer = same facts: clock fields dropped, tied rows compared as a set (order of equal counts is not fixed)."""

    def canon(v):
        if isinstance(v, dict):
            return {k: canon(x) for k, x in v.items() if k not in CLOCK_KEYS}
        if isinstance(v, list):
            return sorted((canon(x) for x in v), key=lambda x: json.dumps(x, sort_keys=True, default=str))
        return v

    try:
        return json.dumps(canon(json.loads(t)), sort_keys=True)
    except ValueError:
        return t


def _upload_own(c, me):
    """A small PDF uploaded through the app as `me` (works on any copy: no reliance on old storage objects)."""
    body = b"%PDF-1.4\n" + f"isolation proof {me.label} {os.urandom(4).hex()}".encode() + b"\n%%EOF\n"
    meta = {
        "filename": "proof.pdf",
        "size": len(body),
        "kind": "document",
        "entity_type": "ticket",
        "entity_id": "proof",
    }
    idem = lambda: {**me.h, "Idempotency-Key": os.urandom(8).hex()}  # noqa: E731
    up = c.post("/uploads/init", json=meta, headers=idem())
    assert up.status_code == 201, (me.label, up.status_code, up.text[:300])
    up = up.json()
    pr = c.put(f"/uploads/{up['id']}/parts/1", content=body,
               headers={**idem(), "X-Part-Sha256": hashlib.sha256(body).hexdigest()})  # fmt: skip
    assert pr.status_code == 200, (me.label, pr.status_code, pr.text[:300])
    done = c.post(f"/uploads/{up['id']}/complete", headers=idem())
    assert done.status_code in (200, 201), (me.label, done.status_code, done.text[:300])
    return done.json()["id"], body


def own_links(c, db, people):
    """MC3-r1: refusals alone missed that a non-home company's own signed file links never opened. Each company
    uploads a file, opens its own link with no session (as a browser does); the link moved to another company's file,
    or with a changed c=, must fail. Export links: the newest DONE export of the company, when there is one."""
    out, ok, files = {}, True, {}
    trio = people[:3]  # KKT, A, B
    for me in trio:
        files[me.cid] = _upload_own(c, me)
    for me in trio:
        fid, body = files[me.cid]
        other = next(o for o in trio if o.cid != me.cid)
        u = c.get(f"/files/{fid}/url", headers=me.h).json()["url"].removeprefix("/api")
        first = c.get(u, follow_redirects=False)  # 200 streamed, or 307 to the storage's own signed URL
        got = c.get(u, follow_redirects=True)
        r = {"file_own": first.status_code, "same_bytes": got.status_code == 200 and got.content == body,
             "moved_to_other_file": c.get(u.replace(fid, files[other.cid][0])).status_code,
             "c_changed": c.get(u.replace(f"c={me.cid}", f"c={other.cid}")).status_code}  # fmt: skip
        ok &= (
            r["file_own"] in (200, 307)
            and r["same_bytes"]
            and r["moved_to_other_file"] == 403
            and r["c_changed"] == 403
        )
        e = db.exports.find_one({"company_id": me.cid, "status": "DONE"}, {"id": 1}, sort=[("created_at", -1)])
        if (
            e
            and (got := c.get(f"/exports/{e['id']}", headers=me.h)).status_code == 200
            and got.json().get("download_url")
        ):
            r["export_own"] = c.get(got.json()["download_url"].removeprefix("/api"), follow_redirects=False).status_code
            ok &= r["export_own"] in (200, 410)  # 410 = past its 7-day retention (still answered as the right company)
        out[me.label] = r
    out["ok"] = bool(ok)
    return out


def suspend_check(c, db, home, A, B):
    """Suspend B as the platform → B signed out, A untouched → reactivate (Platform Owner session minted in-process)."""
    from tools.mint_test_session import mint

    em = (os.environ.get("OWNER_BOOTSTRAP_EMAIL") or "").strip().lower()
    if not em:
        return {"ok": False, "why": "no OWNER_BOOTSTRAP_EMAIL"}
    s = LOOP.run_until_complete(mint(em, 10, "MC3 isolation proof: suspend check"))
    po = {
        "Authorization": "Bearer " + c.post("/auth/refresh", json={"refresh_token": s["kkt_rt"]}).json()["access_token"]
    }
    r1 = c.post(f"/platform/companies/{B.cid}/suspend", headers=po, json={"reason": "MC3 isolation proof"}).status_code
    b_after, a_after = c.get("/projects", headers=B.h).status_code, c.get("/projects", headers=A.h).status_code
    r2 = c.post(f"/platform/companies/{B.cid}/reactivate", headers=po).status_code
    return {"suspend": r1, "b_after": b_after, "a_after": a_after, "reactivate": r2,
            "ok": r1 == 200 and b_after == 401 and a_after == 200 and r2 == 200}  # fmt: skip


def plain(r):
    L = [f"# Isolation proof — {'PASS' if r['PASS'] else 'FAIL'}", "",
         f"Companies: {', '.join(r['companies'].values())}",
         f"GET routes: {r['get_total']} in OpenAPI, {len(r['excluded'])} excluded (reasons in JSON), "
         f"coverage {r['coverage']['get_routes']}; answers {r['status']}",
         f"Leaks (ids / numbers / names / phones / emails / amounts / file names): {len(r['leaks'])}",
         f"Search / filter calls with the other company's name and ids: {r.get('filter_calls', 0)}",
         f"Id write routes (update / delete / actions / files) with other companies' ids: {r['write_done']} of {r['write_total']} "
         f"({r['coverage']['id_write_routes']}); 2xx answers: {len(r['write_2xx'])}; answers {r['write_status']}",
         f"Per-company digests changed by the write attack: {r['digests_changed']}",
         f"Report caches A→B→A: {r['cache_a_b_a']['routes']} routes; A changed {len(r['cache_a_b_a']['a_changed'])}; "
         f"B saw A {len(r['cache_a_b_a']['b_saw_a'])}",
         f"Background jobs run per company: {len(r['jobs'])} ({sum('ERROR' in j for j in r['jobs'])} errors)",
         f"Ownership: {r['ownership']['references_checked']} references checked, {len(r['ownership']['cross_company'])} cross-company",
         f"Numbering per company: {r['numbering']}", f"Suspend B: {r['suspend']}",
         f"Own signed links open (no session), moved c= refused: {r['own_links']}",
         f"Platform-only as A: {r['platform_only_as_A']}", f"5xx / errors: {len(r['errors'])}",
         f"Owner-app cache A→B→A (OA2): {r.get('owner_app_cache')}"]  # fmt: skip
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
