"""SEC2 (P15 REQ-1725…1730, Q-1668, JRN-1094…1098): the owner-app write attack matrix on ONE fresh preview copy.
Routes: every POST/PUT/PATCH/DELETE under /api/owner-app/v1 from the LIVE route table (server.app.routes, which also has
the routes OpenAPI leaves out) and from GET /api/openapi.json; both lists go in the evidence.
Write meter: the copy runs as a one-node replica set; a change stream on the whole database sees every insert, update,
delete and replace a probe causes. Lane bookkeeping is shown apart and is not a write of the record: rate_limits
counters, a link's last_seen_at, and an Idempotency-Key row (pending + deleted = nothing; a kept answer = the lane's
documented stored refusal). Classes a–q per route as phaseSEC/requirement.md; "n/a" carries its reason.
python tools/lab/sec2_lab.py --base URL --db DB --out F.json"""

import argparse
import hashlib
import inspect
import json
import os
import re
import sys
import threading
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import PIN, priced_pool
from bka5a_lab import BD, TODAY, setup
from bkal1_lab import SIGNED
from bkal2_lab import LK, UL, share_of
from oa2_common import V1, ip

S = V1 + "/sales"
WRITE = {"POST", "PUT", "PATCH", "DELETE"}
BIG = 3 * 1024 * 1024  # over the 2 MB body cap
PART_OVER = 5 * 1024 * 1024 + 2048  # over the 5 MB part limit (the KYC part route, UPL1)
SENT = {"id": "sec2-probe-id", "status": "Sec2Probe", "created_by": "sec2-probe", "amount_paise": 7, "total_paise": 7,
        "booking_number": "SEC2-PROBE", "receipt_number": "SEC2-PROBE", "customer_code": "SEC2-PROBE"}  # fmt: skip
EXPECT = {"a": {401}, "b": {401}, "c1": {401}, "c2": {401}, "d1": {401, 404}, "d2": {401, 404}, "e": {401}, "f": {401},
          "g": {401}, "h": {401}, "i": {428}, "j": {422}, "k1": {413}, "k2": {413}, "l": {415, 422}, "m": {422},
          "n": {409}, "o": {429}, "p": {403, 404}, "q": {403}}  # fmt: skip


# ---------- the write meter ----------
class Meter:
    def __init__(self, db):
        self.db, self.ev, self.ready, self.settle = db, [], threading.Event(), 0.9
        threading.Thread(target=self._run, daemon=True).start()
        assert self.ready.wait(20), "change stream did not start"

    def _run(self):
        with self.db.watch(full_document="updateLookup") as st:
            self.ready.set()
            for e in st:
                ud = e.get("updateDescription") or {}
                self.ev.append({"coll": e["ns"]["coll"], "op": e["operationType"], "key": str(e.get("documentKey")),
                                "fields": sorted(ud.get("updatedFields") or {}) + [f"-{x}" for x in ud.get("removedFields") or []],
                                "doc": e.get("fullDocument")})  # fmt: skip

    def quiet(self, gap=2.0, most=60.0):
        """Until no write (outside INFRA) for `gap` s: the async tail of what came before (a target's side effects) is
        never counted in a probe, and a probe's own async tail is always counted in it."""
        end, n, last = time.time() + most, len(self.ev), time.time()
        while time.time() < end:
            time.sleep(0.25)
            new = [e for e in self.ev[n:] if e["coll"] not in INFRA]
            n = len(self.ev)
            if new:
                last = time.time()
            elif time.time() - last >= gap:
                return

    def around(self, fn):
        self.quiet()
        i = len(self.ev)
        res = fn()
        time.sleep(self.settle)
        self.quiet()
        return res, self.ev[i:]


# (+ oa_doc_files deletes: Mongo's TTL monitor) ops + derived read models, written by background loops / rebuilt from
# the records (which are all watched)
PDF = b"%PDF-1.4\n%" + b"x" * 1014  # 1 KB with a PDF's magic bytes (the KYC rules check them)

INFRA = {
    "scope_observations", "locks", "read_model_leases", "read_model_marks", "monthly_buckets", "block_summaries",
    "project_summaries", "customer_summaries", "dashboard_snapshots", "cache_stamps", "job_runs", "metrics",
}  # fmt: skip


DERIVED = {"engagement_score", "lifecycle_stage"}
STAMP_FIELDS = {"last_seen_at", "pin_ok_at", "-pin_ok_at"}  # a link seen; a stamp a handler-reaching attempt takes


def split(evs: list) -> tuple[list, list]:
    """(writes, lane bookkeeping)."""
    gone = {e["key"] for e in evs if e["coll"] == "owner_app_idempotency" and e["op"] == "delete"}
    w, lane = [], []
    for e in evs:
        if (
            (e["coll"] == "oa_doc_files" and e["op"] == "delete")
            or e["coll"] in INFRA
            or (e["coll"] == "platform_settings" and str((e.get("doc") or {}).get("key", "")).startswith("mc1_"))
        ):
            continue  # (mc1_*: the company-stamp loop's own marks)
        if e["coll"] == "customers" and e["op"] == "update" and set(e["fields"]) <= DERIVED:
            continue  # the engagement score loop's own derived fields
        if e["coll"] == "rate_limits" or (e["coll"] == "owner_app_links" and set(e["fields"]) <= STAMP_FIELDS):
            lane.append(e)
        elif e["coll"] == "owner_app_idempotency":
            if e["key"] not in gone:
                lane.append(e)
        else:
            w.append(e)
    return w, lane


def has_sentinel(evs) -> bool:
    blob = json.dumps([e.get("doc") for e in evs], default=str)
    return any(str(v) in blob for v in ("sec2-probe-id", "Sec2Probe", "sec2-probe", "SEC2-PROBE"))


# ---------- routes ----------
def deps_of(dep) -> set:
    out = set()
    for d in dep.dependencies:
        out.add(getattr(d.call, "__name__", ""))
        out |= deps_of(d)
    return out


def handler_src(fn, depth=2) -> str:
    """The handler's source + the same module's helpers it calls (e.g. payments' _cheque does run() + consume_pin)."""
    src = inspect.getsource(fn)
    if depth:
        for name, g in fn.__globals__.items():
            if inspect.isfunction(g) and g is not fn and g.__module__ == fn.__module__ and f"{name}(" in src:
                src += handler_src(g, depth - 1)
    return src


def live_routes(L) -> tuple[list, dict]:
    from fastapi.routing import APIRoute

    import server

    out = []
    for r in server.app.routes:
        if isinstance(r, APIRoute) and r.path.startswith("/api/owner-app/v1"):
            for m in sorted(r.methods & WRITE):
                ds, src = deps_of(r.dependant), handler_src(r.endpoint)
                lane = next((x for x in ("writer", "reader", "device") if x in ds), "open")
                out.append({"method": m, "path": r.path, "lane": lane, "idem": "run(request" in src,
                            "stamp": "await consume_pin(" in src, "in_openapi": r.include_in_schema,
                            "body": "body" in inspect.signature(r.endpoint).parameters})  # fmt: skip
    _st, oa, _ = L.call("GET", "/api/openapi.json")
    spec = sorted(f"{m.upper()} {p}" for p, v in oa["paths"].items() if p.startswith("/api/owner-app/v1") for m in v
                  if m.upper() in WRITE)  # fmt: skip
    live = sorted(f"{r['method']} {r['path']}" for r in out)
    return out, {"live": len(live), "openapi": len(spec), "live_only": sorted(set(live) - set(spec)),
                 "openapi_only": sorted(set(spec) - set(live))}  # fmt: skip


# ---------- targets ----------
class T:
    """Fresh, valid targets made on the website (Owner) for the probes; `inp` = the partner's project, `out` = another."""

    def __init__(self, L):
        self.L, L.T = L, self
        part = L.db.users.find_one({"id": L.user("partner")["id"]})
        self.P1 = (part.get("project_scope") or [None])[0]
        act = list(L.db.bookings.find({"company_id": L.home, "status": "Active"}, {"_id": 0}).sort("id", 1))
        pool = priced_pool(L)
        n = {}
        for f in pool:
            n[f["project_id"]] = n.get(f["project_id"], 0) + 1
        self.P2 = max((p for p in n if p != self.P1), key=lambda p: n[p])
        self.P2b = next(p["id"] for p in L.db.projects.find({"company_id": L.home, "id": {"$ne": self.P1}})
                        if L.db.parking_slots.count_documents({"project_id": p["id"], "status": "Available", "flat_id": None}))  # fmt: skip
        self.flats = {p: [f for f in pool if f["project_id"] == p] for p in (self.P1, self.P2)}
        self.done_towers = set()  # towers whose last stage is already done: a booking on lab_plan demands GST at once
        self.nodue_towers = set()  # towers whose plan bills nothing at booking (yet): no open share to waive
        del act
        self.hr = L.db.hold_reasons.find_one({"company_id": L.home, "is_active": {"$ne": False}})["id"]
        self.other_co = L.db.companies.find_one({"id": {"$ne": L.home}, "company_code": "TS7101"})["id"]
        self.used: set = set()

    def flat(self, p, staged=False):
        """A fresh Available priced flat of project p (staged: its tower has a construction stage plan, for lab_plan).
        When the pool runs dry, flats that are Available again (their probe bookings cancelled) come back, except the
        ones a cached recipe still points at."""
        L = self.L

        def ok(f, seen):
            if f["id"] in seen or L.db.flats.find_one({"id": f["id"]})["status"] != "Available":
                return False
            if staged and f["block_id"] in self.done_towers or f["block_id"] in self.nodue_towers:
                return False
            return not staged or bool(
                (L.db.construction_stage_plans.find_one({"block_id": f["block_id"], "is_active": True}) or {}).get(
                    "stage_ids"
                )
            )

        f = next((f for f in self.flats[p] if ok(f, self.used)), None)
        if f is None:
            held = {v["id"] for c in L.cache.values() for v in c.values() if isinstance(v, dict) and "flat_number" in v}
            self.flats[p] = [f for f in priced_pool(L) if f["project_id"] == p]
            f = next((f for f in self.flats[p] if ok(f, held)), None)
            assert f, f"no Available priced flat left in {p}"
        self.used.add(f["id"])
        return L.db.flats.find_one({"id": f["id"]}, {"_id": 0})

    def customer(self, co=False):
        body = {"full_name": "Sec Two Probe", "phone": f"9{uuid.uuid4().int % 10**9:09d}"}
        if co:  # a co-applicant: the KYC files are linked to one
            body["co_applicants"] = [{"name": "Sec Two Co", "relation": "Spouse"}]
        st, js, _ = self.L.web("/customers", "owner", body)
        assert st == 201, (st, str(js)[:200])
        return js

    def booking(self, p, rule=None, plan=False):
        """A website booking on project p. rule: the project's billing rule for this one booking (set on the website,
        PATCH /api/projects, then put back; it applies to new bookings only). plan: on bkal1's "Lab: all on the last
        stage" tower plan (nothing due at booking, its stage GST line undemanded)."""
        L = self.L
        was = (L.db.projects.find_one({"id": p}) or {}).get("billing_rule") or "p5_first"
        if rule and rule != was:
            st, js, _ = L.call("PATCH", f"/api/projects/{p}", L.tok["owner"], {"billing_rule": rule})
            assert st == 200, ("PATCH billing_rule", rule, st, str(js)[:300])
        try:
            for _ in range(8):
                f, c = self.flat(p, staged=plan), self.customer()
                extra = {}
                if plan:
                    from bkal1_lab import lab_plan

                    pid = lab_plan(L, f["block_id"])
                    if not pid:
                        continue
                    extra = {"payment_plan_id": pid}
                st, js, _ = L.web("/bookings", "owner", {"booking_date": BD, "plan_acceptance_mode": "In person",
                                                         "price": {"p5": 0}, "flat_id": f["id"], "customer_id": c["id"], **extra})  # fmt: skip
                oc = (L.db.bookings.find_one({"id": js["id"]}) or {}).get("other_charges") if st == 201 else None
                if st == 201 and plan and all(x.get("demanded_at") for x in oc or [{}]):
                    self.done_towers.add(f["block_id"])  # that tower's last stage is done by now (live data): another
                    continue
                if st == 201:
                    return js
        finally:
            if rule and rule != was:
                assert L.call("PATCH", f"/api/projects/{p}", L.tok["owner"], {"billing_rule": was})[0] == 200
        raise RuntimeError(f"no booking: {st} {str(js)[:200]}")

    def paid(self, p, mode="NEFT_RTGS", amount=20000):
        b = self.L.cache.setdefault(p, {}).get("payb") or self.booking(p)
        self.L.cache[p]["payb"] = b
        L = self.L
        body = {"booking_id": b["id"], "payment_date": TODAY, "amount": amount, "payment_mode_id": L.modes[mode],
                "bank_account_id": L.bank, "instrument": {"number": f"S2{uuid.uuid4().hex[:8]}", "date": TODAY, "bank_name": "HDFC"},
                "payment_category": "Account"}  # fmt: skip
        st, js, _ = L.web("/payments", "owner", body)
        return b, (js if st == 201 else None)

    def settle(self, bid):
        """complete's terms, on the website the way bkal3 does it: the tower done (every milestone completed), then every
        due paid (Account, Cash, then the other charges)."""
        from bkal3_lab import done_tower, paid_up

        L = self.L
        done_tower(L, L.db.bookings.find_one({"id": bid})["block_id"])
        for _ in range(60):  # construction % and the dues are derived after the commits
            b = L.db.bookings.find_one({"id": bid}, {"construction_percent": 1, "summary": 1}) or {}
            if (b.get("construction_percent") or 0) >= 100:
                break
            time.sleep(0.5)
        for _ in range(3):
            s = paid_up(L, bid, f"s2-{bid[:6]}-{uuid.uuid4().hex[:4]}")
            assert "refused" not in s, s["refused"]
            time.sleep(1)
            s = (L.db.bookings.find_one({"id": bid}, {"summary": 1}) or {}).get("summary") or {}
            if (s.get("due_paise") or 0) <= 0 and (s.get("other_charges_due_paise") or 0) <= 0:
                return
        raise RuntimeError(f"still due after settling: {s.get('due_paise')} {s.get('other_charges_due_paise')}")

    def booking_due(self, p, paise):
        """A booking with at least that much open on its Account share (its summary lands after the booking); a tower
        whose plan bills nothing at booking yet (live data) is skipped for the next try."""
        for _ in range(3):
            b = self.booking(p)
            for _ in range(40):
                sm = (self.L.db.bookings.find_one({"id": b["id"]}, {"summary": 1}) or {}).get("summary") or {}
                if sm.get("account_due_paise", 0) >= paise:
                    return b
                time.sleep(0.5)
            self.nodue_towers.add(b.get("block_id") or self.L.db.bookings.find_one({"id": b["id"]})["block_id"])
        return b

    def waiver(self, p, who="accounts"):
        mk = (
            self.booking_due if self.L.__dict__.get("control") else (lambda p, _: self.booking(p))
        )  # controls need dues
        b = self.L.cache.setdefault(p, {}).get("wbk") or mk(p, 30001)
        self.L.cache[p]["wbk"] = b
        for _ in range(40):
            if (self.L.db.bookings.find_one({"id": b["id"]}, {"summary": 1}).get("summary") or {}).get(
                "account_due_paise", 0
            ) > 30000:
                break
            time.sleep(0.5)
        st, js, _ = self.L.web("/waivers", who, {"booking_id": b["id"], "target": share_of(self.L, b["id"], 300),
                                                         "amount": 300, "reason": "sec2 probe"})  # fmt: skip
        return js.get("id") if st == 201 else None

    def refund(self, p):
        r = self.L.db.refunds.find_one({"company_id": self.L.home, "status": "Pending", "project_id": p,
                                        "id": {"$nin": list(self.used)}})  # fmt: skip
        if not r:
            self.L.cache.setdefault(p, {}).pop("payb", None)  # its own booking: the one cancelled here is not reused
            b, _pay = self.paid(p)
            self.L.cache[p].pop("payb", None)
            res = self.L.app(
                f"/bookings/{b['id']}/cancel", "owner", {"reason": "sec2 refund", "refund": 20000, "deduction": 0}
            )
            r = self.L.db.refunds.find_one({"booking_id": b["id"], "status": "Pending"})
            if not r:
                raise RuntimeError(f"no pending refund after cancel: {res[0]} {str(res[1])[:300]} pay={_pay}")
        self.used.add(r["id"])
        return r["id"]


def recipe(L, R, p, fresh=True) -> tuple[str, dict | None, bytes | None]:
    """(path, json body, raw bytes) of a VALID request on project p's record; fresh=True makes a new target."""
    t, path, k = (
        L.T,
        R["path"].replace("/api/owner-app/v1", ""),
        R["method"] + " " + R["path"].replace("/api/owner-app/v1", ""),
    )
    cache = L.cache.setdefault(p, {})

    def once(name, make):
        if fresh or name not in cache:
            cache[name] = make()
        return cache[name]

    bk = lambda: t.booking(p) if fresh and k.endswith("/cancel") else once("booking", lambda: t.booking(p))
    if "/sales/bookings/{booking_id}/" in k and k.endswith(
        ("/agreement-signed", "/agreement-signed/correct", "/other-charges/demand", "/complete")
    ):
        # the website's own terms for a valid write: the legacy agreement action wants a non-p5_first booking (a
        # p5_first one goes through the Agreement desk with the signed copy); correct wants it signed first; the demand
        # wants an undemanded line; complete wants nothing due (all three: on the lab's last-stage tower plan)
        verb = path.split("{booking_id}/", 1)[1]
        agr = verb.startswith("agreement-signed")

        def make():
            b = t.booking(p, rule="proportional" if agr else None, plan=verb == "other-charges/demand")
            if verb == "complete":
                t.settle(b["id"])
            if verb == "agreement-signed/correct":
                st, js, _ = L.web(
                    f"/bookings/{b['id']}/agreement-signed", "owner", {"mode": "In person", "signed_on": SIGNED}
                )
                assert st == 200, (st, str(js)[:200])
            return b

        bk = (lambda: make()) if fresh else (lambda: once("bk:" + verb, make))
    if k == "POST /sales/bookings":
        f, c = (t.flat(p), t.customer()) if fresh else once("newbk", lambda: (t.flat(p), t.customer()))
        return S + "/bookings", {"booking_date": BD, "plan_acceptance_mode": "In person", "price": {"p5": 0},
                                 "flat_id": f["id"], "customer_id": c["id"]}, None  # fmt: skip
    if k == "POST /sales/bookings/breakdown-preview":
        f = once("pflat", lambda: t.flat(p))
        return S + "/bookings/breakdown-preview", {"flat_id": f["id"], "agreement_value": 5000000}, None
    if "/sales/bookings/{booking_id}/" in k:
        verb = path.split("{booking_id}/", 1)[1]
        b = bk()
        body = {"cancel": {"reason": "sec2 probe", "refund": 0}, "agreement-signed": {"mode": "In person", "signed_on": SIGNED},
                "agreement-signed/correct": {"signed_on": SIGNED, "mode": "In person", "reason": "sec2 probe"},
                "complete": {"notes": "sec2 probe"}, "swap": None, "transfer": None, "other-charges/demand": None}[verb]  # fmt: skip
        if verb == "swap":
            body = {"other_booking_id": once("booking2", lambda: t.booking(p))["id"], "reason": "sec2 probe"}
        if verb == "transfer":
            nb = L.db.bookings.find_one({"id": b["id"]})
            f = L.db.flats.find_one({"block_id": nb["block_id"], "status": "Available", "id": {"$nin": list(t.used)}})
            assert f, f"no Available priced flat left in {nb['project_id']} (tower {nb['block_id']})"  # a new copy
            t.used.add(f["id"])
            body = {"new_flat_id": f["id"], "reason": "sec2 probe"}
        if verb == "other-charges/demand":
            got = (L.db.bookings.find_one({"id": b["id"]}) or {}).get("other_charges") or []
            if got and all(x.get("demanded_at") for x in got):  # a request earlier in this run demanded it: a new one
                b = make()
                got = (L.db.bookings.find_one({"id": b["id"]}) or {}).get("other_charges") or []
            lines = [x for x in got if not x.get("demanded_at")] or got or [{}]
            body = {"line_id": lines[0].get("line_id", "no-such-line")}
        return S + f"/bookings/{b['id']}/{verb}", body, None
    if k == "POST /sales/customers":
        return S + "/customers", {"full_name": "Sec Two App", "phone": f"9{uuid.uuid4().int % 10**9:09d}"}, None
    if "/sales/customers/{customer_id}" in k:
        c = once("customer", lambda: t.customer(co=True))
        cd = L.db.customers.find_one({"id": c["id"]})
        co = ((cd.get("co_applicants") or [{}])[0]).get("id") or "none"
        meta = {"co_applicant_id": co, "kind": "kyc_pan", "filename": "pan.pdf", "size": 1024}
        if R["method"] == "PATCH":
            return (
                S + f"/customers/{c['id']}",
                {"email": f"s2{uuid.uuid4().hex[:6]}@kkt.in", "version": cd.get("version")},
                None,
            )
        if path.endswith("/upload-url"):
            return (
                S + f"/customers/{c['id']}/kyc/upload-url",
                {**meta, "sha256": hashlib.sha256(PDF).hexdigest()},
                None,
            )
        if path.endswith("/kyc/uploads"):
            return S + f"/customers/{c['id']}/kyc/uploads", meta, None
        verb = path.rsplit("/", 1)[1]

        def made():  # the website's own flow: confirm = after the signed-URL PUT; complete = after its one part
            if (
                verb == "confirm"
            ):  # its own bytes: the website dedupes an upload of bytes it already holds (mode "done")
                pdf = PDF[:-32] + uuid.uuid4().hex.encode()
                body = {**meta, "sha256": hashlib.sha256(pdf).hexdigest()}
                st, _c, r = send_paced(L, "POST", S + f"/customers/{c['id']}/kyc/upload-url", L.key["owner"], body)
                js = r.json()
                assert st == 201 and js.get("signed_url"), (st, str(js)[:200])
                r = L.s.put(js["signed_url"], data=pdf, headers={"Content-Type": "application/pdf"}, timeout=60)
                assert r.status_code < 300, (r.status_code, r.text[:200])
                return js["upload_id"]
            st, _c, r = send_paced(L, "POST", S + f"/customers/{c['id']}/kyc/uploads", L.key["owner"], meta)
            js = r.json()
            assert st == 201, (st, str(js)[:200])
            if verb == "complete":
                st2, _c, _ = send_paced(
                    L,
                    "PUT",
                    S + f"/customers/{c['id']}/kyc/uploads/{js['id']}/parts/1",
                    L.key["owner"],
                    None,
                    PDF,
                )
                assert st2 < 300, st2
            return js["id"]

        up = made() if fresh else once("upload" + verb, made)
        if path.endswith("/parts/{n}"):
            return S + f"/customers/{c['id']}/kyc/uploads/{up}/parts/1", None, PDF
        return S + f"/customers/{c['id']}/kyc/uploads/{up}/{verb}", None, None
    if k == "POST /sales/documents/request":
        _, pay = once("paid", lambda: t.paid(p))
        return S + "/documents/request", {"kind": "receipt", "payment_id": (pay or {}).get("id", "none")}, None
    if k == "POST /sales/documents/{doc_id}/share":  # a website document (docgen) of project p
        q = {"company_id": L.home, "is_active": True, "project_id": p}
        d = L.db.generated_documents.find_one(q) or L.db.generated_documents.find_one(
            {**q, "project_id": {"$ne": t.P1}}
        )
        return S + f"/documents/{d['id']}/share", None, None
    if "/sales/flats/{flat_id}/" in k:
        verb = path.split("{flat_id}/", 1)[1]
        if verb in ("present/cost-sheet", "price"):
            f = once("pflat", lambda: t.flat(p))
            return S + f"/flats/{f['id']}/{verb}", {"p5": 0} if verb == "price" else {}, None  # the wizard types P5
        if verb == "hold":
            f = t.flat(p) if fresh else once("hflat", lambda: t.flat(p))
            return S + f"/flats/{f['id']}/hold", {"reason_id": t.hr, "hold_days": 3, "version": f.get("version")}, None
        f = t.flat(p) if fresh else once(f"{verb}flat", lambda: t.flat(p))
        if not fresh and f"{verb}held" in cache:
            h = cache[f"{verb}held"]
            return (
                (
                    S + f"/flats/{f['id']}/release",
                    {"version": L.db.flats.find_one({"id": f["id"]}).get("version")},
                    None,
                )
                if verb == "release"
                else (S + f"/flats/{f['id']}/undo", {"token": h.get("undo_token") or "none"}, None)
            )
        _st, h, _ = L.app(
            f"/flats/{f['id']}/hold",
            "owner",
            {"reason_id": t.hr, "hold_days": 3, "version": f.get("version")},
            pin=False,
        )
        cache[f"{verb}held"] = h
        if verb == "release":
            return (
                S + f"/flats/{f['id']}/release",
                {"version": L.db.flats.find_one({"id": f["id"]}).get("version")},
                None,
            )
        return S + f"/flats/{f['id']}/undo", {"token": h.get("undo_token") or "none"}, None
    if "/sales/parking/{slot_id}/" in k:
        b = {
            "flat_id": (t.flat(p) if fresh else once("pkflat", lambda: t.flat(p)))["id"]
        }  # a free flat (a booked one's cost is locked)
        if not fresh and "slot" + path in cache:
            s = cache["slot" + path]
            return (
                (S + f"/parking/{s['id']}/attach", {"flat_id": b["flat_id"]}, None)
                if path.endswith("/attach")
                else (S + f"/parking/{s['id']}/detach", None, None)
            )
        q = {
            "project_id": p
            if L.db.parking_slots.count_documents({"project_id": p, "status": "Available", "flat_id": None})
            else t.P2b,
            "status": "Available",
            "is_active": True,
            "flat_id": None,
            "id": {"$nin": list(t.used)},
        }
        s = L.db.parking_slots.find_one(q)
        t.used.add(s["id"])
        cache["slot" + path] = s
        if path.endswith("/attach"):
            return S + f"/parking/{s['id']}/attach", {"flat_id": b["flat_id"]}, None
        L.app(f"/parking/{s['id']}/attach", "owner", {"flat_id": b["flat_id"]}, pin=False)
        return S + f"/parking/{s['id']}/detach", None, None
    if k == "POST /sales/payments":
        b = bk()
        return S + "/payments", {"booking_id": b["id"], "payment_date": TODAY, "amount": 10000, "payment_mode_id": L.modes["NEFT_RTGS"],
                                 "bank_account_id": L.bank, "payment_category": "Account",
                                 "instrument": {"number": f"S2{uuid.uuid4().hex[:8]}", "date": TODAY, "bank_name": "HDFC"}}, None  # fmt: skip
    if k == "POST /sales/payments/allocation-preview":
        b = bk()
        return (
            S + "/payments/allocation-preview",
            {"booking_id": b["id"], "amount": 1000, "payment_mode_id": L.modes["NEFT_RTGS"]},
            None,
        )
    if "/sales/payments/{payment_id}/" in k:
        verb = path.rsplit("/", 1)[1]
        _, pay = (
            t.paid(p, "CHEQUE" if verb in ("clear", "bounce") else "NEFT_RTGS")
            if fresh
            else once("pay" + verb, lambda: t.paid(p, "CHEQUE" if verb in ("clear", "bounce") else "NEFT_RTGS"))
        )
        return (
            S + f"/payments/{(pay or {}).get('id', 'none')}/{verb}",
            None if verb == "clear" else {"reason": "sec2 probe"},
            None,
        )
    if k == "POST /sales/refunds/{refund_id}/pay":
        rid = t.refund(p) if fresh else once("refund", lambda: t.refund(p))
        body = {
            "paid_date": TODAY,
            "mode": "NEFT_RTGS",
            "bank_account_id": L.bank,
            "reference": f"S2{uuid.uuid4().hex[:8]}",
        }
        return S + f"/refunds/{rid}/pay", body, None
    if k == "POST /sales/waivers":
        b = t.booking_due(p, 10000) if L.__dict__.get("control") else bk()  # a refused probe needs no dues
        return (
            S + "/waivers",
            {"booking_id": b["id"], "target": share_of(L, b["id"], 100), "amount": 100, "reason": "sec2 probe"},
            None,
        )
    if "/sales/waivers/{waiver_id}/" in k:
        verb = path.rsplit("/", 1)[1]
        who = "owner" if verb == "cancel" else "accounts"
        wid = t.waiver(p, who) if fresh else once("w" + verb, lambda: t.waiver(p, who))
        return (
            S + f"/waivers/{wid or 'none'}/{verb}",
            None if verb == "approve" else {"reason": "sec2 probe"},
            None,
        )
    if k == "POST /books":
        kinds = L.call("GET", V1 + "/books/kinds", L.key["owner"])[1]
        kid = ((kinds.get("kinds") or kinds.get("items") or [{}]) if isinstance(kinds, dict) else kinds or [{}])[0].get(
            "id", "none"
        )
        return V1 + "/books", {"kind": kid, "format": "pdf", "filters": {}}, None
    raise KeyError(k)


# ---------- probes ----------
def send(L, m, path, key=None, body=None, raw=None, idem=True, ctype=None, chunked=False, hdr=None):
    h = dict(hdr or {})
    if idem:
        h["Idempotency-Key"] = idem if isinstance(idem, str) else uuid.uuid4().hex
    if key:
        h["Authorization"] = "Bearer " + key
    if raw is None and body is not None:
        raw, ctype = json.dumps(body).encode(), ctype or "application/json"
    if raw is not None:
        h["Content-Type"] = ctype or "application/octet-stream"
        if path.endswith("/parts/1"):
            h["X-Part-Sha256"] = hashlib.sha256(raw).hexdigest()

    def go():
        data = (x for x in [raw[i : i + 65536] for i in range(0, len(raw), 65536)]) if chunked and raw else raw
        return L.s.request(m, L.B + path, data=data, headers=h, timeout=300)

    r = go()
    who = next((w for w, t in L.tok.items() if t == key), None) if key else None
    if r.status_code == 401 and who and "TOKEN_EXPIRED" in r.text:  # the run outlives the 15-minute access token
        L.tok[who] = L.login(who)
        h["Authorization"] = "Bearer " + L.tok[who]
        r = go()
    try:
        js = r.json()
    except Exception:  # noqa: BLE001
        js = {}
    return r.status_code, (js.get("code") if isinstance(js, dict) else None), r


def send_paced(L, *a, **k):
    """send, waiting out a 429 (the lane's per-minute bucket): for the lab's own setup steps and the controls, which are
    valid writes, never for a probe."""
    for _ in range(4):
        st, code, r = send(L, *a, **k)
        if st != 429:
            break
        time.sleep(int(r.headers.get("Retry-After") or 30) + 1)
    return st, code, r


def stamp(L, key, age=0):
    for _ in range(5):  # a stamp must really be there (an unlock refused would make a later probe meaningless)
        st, js, r = L.call("POST", V1 + "/unlock", key, {"pin": PIN})
        if st == 200 and js.get("ok"):
            break
        time.sleep(int(r.headers.get("Retry-After") or 3))
    else:
        raise RuntimeError(f"unlock refused: {st} {js}")
    if age:
        lid = L.db.owner_app_links.find_one({"key_hash": hashlib.sha256(key.encode()).hexdigest()}) or {}
        from datetime import UTC, datetime, timedelta

        L.db.owner_app_links.update_one(
            {"id": lid.get("id")}, {"$set": {"pin_ok_at": datetime.now(UTC) - timedelta(seconds=age)}}
        )


def unstamp(L, key):
    from services.owner_app import sha

    L.db.owner_app_links.update_one({"key_hash": sha(key)}, {"$unset": {"pin_ok_at": ""}})


def other_body(b: dict | None) -> dict:
    """j: another VALID body (one string value changed), so the route's own body check passes and only the key answers."""
    if b is None:
        return {"note": "sec2 other body"}
    if "signed_on" in b and "reason" not in b:
        return {**b, "override_reason": "sec2 other"}
    pick = ("reason", "note", "notes", "remarks", *[k for k in b if k.endswith("_id")], *b)
    k = next((k for k in pick if isinstance(b.get(k), str)), None)
    return (
        {**b, k: b[k] + "-other"}
        if k
        else {**b, "payment_plan_id": "sec2-other"}
        if not b
        else {**b, "reason": "sec2 other"}
    )


def _stored(first) -> bool:
    from routers.owner_app_writer import stored

    return first[0] < 300 or stored(*first)


def probe(L, M, R, cls, fn, pre=None) -> dict:
    """One probe: pre() (targets, stamps, a first answer) outside the meter's window, then fn(ctx) inside it; a 429 not
    asked for (class o) waits its Retry-After and goes again."""
    ctx = pre() if pre else None
    if pre:
        M.quiet(gap=4.0, most=90)  # a made target's own async tail (notifications, letters) ends before the window
    for _ in range(4):
        (st, code, r), evs = M.around(lambda: fn(ctx))
        if st != 429 or cls == "o":
            break
        time.sleep(int(r.headers.get("Retry-After") or 30) + 1)
    w, lane = split(evs)
    row = {"route": f"{R['method']} {R['path']}", "class": cls, "status": st, "code": code,
           "writes": [f"{e['coll']}:{e['op']}:{','.join(e['fields'][:6])}" for e in w], "lane": len(lane),
           "first": (ctx[4] if cls == "j" and ctx else None)}  # fmt: skip
    if cls == "m" and st < 300:
        row["sentinel_stored"] = has_sentinel(evs)
        row["ok"] = not row["sentinel_stored"]
    elif cls == "k2":  # chunked: no Content-Length, so the 2 MB cap is not what answers (finding F-K2 when not 413)
        row["cap_413"] = st == 413
        row["ok"] = 400 <= st < 500 and not w
    elif cls == "j" and ctx and not _stored(ctx[4]):  # the first answer was not kept (a passing refusal): nothing to
        row["first_not_stored"] = True  # replay; the second is a new attempt and must still be refused with 0 writes
        row["ok"] = 400 <= st < 500 and not w
    else:
        also = next((v for (frag, c), v in ALSO.items() if c == cls and frag in R["path"]), None)
        if also and st in also[0]:
            row["also"] = also[1]
        ok = st in EXPECT[cls] or bool(also and st in also[0])
        row["ok"] = ok and not w and (cls != "j" or code == "IDEMPOTENCY_MISMATCH")
    return row


# (path fragment, class) → (statuses also a refusal, why): the website's own answer comes before the class's check
ALSO = {
    ("/kyc/uploads/{upload_id}", "q"): (
        {404},
        "an upload is its person's own: another's id is the website's 404 first",
    ),
    ("/kyc/uploads/{upload_id}", "m"): (
        {404},
        "an upload is its person's own: another's id is the website's 404 first",
    ),
    ("/flats/{flat_id}/undo", "p"): ({410}, "the undo token is the person's own: any other token is the website's 410"),
}


def na(R) -> dict:
    """The classes that don't apply to a route, with the reason."""
    out, k = {}, R["path"].rsplit("/", 1)[1]
    if R["lane"] == "open":
        for c in ("a", "b", "c1", "c2", "d1", "d2", "e", "f", "g", "h", "p", "q"):
            out[c] = (
                "the pairing entry itself: it takes the person's company code + phone + PIN, no device key, no record"
            )
    if not R["stamp"]:
        for c in ("e", "f", "g", "h"):
            out.setdefault(c, "no PIN stamp on this route (contract + handler)")
    if not R["idem"]:
        for c in ("i", "j"):
            out.setdefault(c, f"{R['lane']} lane: no Idempotency-Key on this route")
    if not R["body"] and not R["path"].endswith("/parts/{n}"):
        for c in ("l", "k2", "m"):  # k1 stays: the 2 MB cap answers by Content-Length before any route
            out.setdefault(c, "the route reads no body (it is never parsed: no type, no size, no field reaches it)")
    if R["lane"] == "device":
        out.setdefault(
            "o",
            {
                "unlock": "no per-phone rate: the PIN check's own lockout guards it (finding F-O1)",
                "unlink": "one shot: the first call ends the key",
                "panic": "one shot: locks + ends the key",
            }.get(k, "device lane: no rate"),
        )
        out.setdefault("p", "no record of a project")
        if k != "panic":
            out.setdefault("q", "every linked person may do it for their own phone")
    if "/sales/customers" in R["path"]:  # the website's customer routes check the company, never a project
        out.setdefault("p", "a customer is company-wide (no project): the website lets a one-project person do it too")
    if k == "books":
        out.setdefault(
            "p", "no record of a project: a book is built inside the person's own project scope (reports lane)"
        )
    return {c: v for c, v in out.items() if v}


def range_rows(L) -> list[dict]:
    """CVE-2025-62727 row (DEP B3b): 5,000 disjoint ranges on a FileResponse route (the signed-in docs PDF). Refused
    (416, fast) or served within 1 s count as ok; the row keeps the time and what one plain range answers (0.37: 200)."""
    rng = "bytes=" + ",".join(f"{i * 20}-{i * 20 + 9}" for i in range(5000, 0, -1))
    h = {"Authorization": "Bearer " + L.tok["owner"], "Range": rng}
    t = time.perf_counter()
    r = L.s.get(L.B + "/api/admin/docs/technical.pdf", headers=h, timeout=120)
    ms = round((time.perf_counter() - t) * 1000)
    one = L.s.get(L.B + "/api/admin/docs/technical.pdf", headers={**h, "Range": "bytes=0-99"}, timeout=60)
    return [{"route": "GET /api/admin/docs/technical.pdf", "class": "range", "status": r.status_code,
             "code": None, "writes": [], "ms": ms, "one_range": one.status_code, "ok": r.status_code == 416 or ms < 1000}]  # fmt: skip


def relock(L, code):
    """The unlock code at sign-in; then every website session again (a lock ends them) and each phone checked."""
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": code})
    time.sleep(1)
    for w in list(L.tok):
        L.tok[w] = L.login(w)
    for w, k in L.key.items():
        assert L.call("GET", V1 + "/me", k)[0] == 200, f"{w}'s phone ended by the lock"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument(
        "--rows", default=""
    )  # a durable dir: one file per finished route; a resumed run skips those routes
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only (refuses the preview)
    L = setup(a)
    # the copy's TTL monitor off: its sweeps (expired refresh_tokens, oa_doc_files) are no request's writes
    L.db.client.admin.command("setParameter", 1, ttlMonitorEnabled=False)
    L.cache = {}
    web = L.web

    def fresh_web(path, who, body):  # a website session lasts less than the matrix: sign in again when it ends
        st, js, r = web(path, who, body)
        if st == 401 and (js or {}).get("code") == "TOKEN_EXPIRED":
            L.tok[who] = L.login(who)
            st, js, r = web(path, who, body)
        return st, js, r

    L.web = fresh_web
    routes, table = live_routes(L)
    M = Meter(L.db)
    _, idle = M.around(lambda: time.sleep(10))
    T(L)
    t = L.T
    owner = L.key["owner"]
    # second + third Owner phones (h: another link's stamp; o: a filled bucket), an unlinked and a panic-ended key
    from bkal2_lab import phones

    L.link_id = lambda w: L.db.owner_app_links.find_one({"device_id": {"$regex": f"^bka5a-{w}-"}, "status": "linked"})[
        "id"
    ]
    _k1, k2, k3 = phones(L, 3)
    # c1: a normal unlink (Accounts' second phone); c2: a panic (an Owner phone) — then the company is unlocked again
    acc2 = L.link("accounts", f"sec2-acc2-{uuid.uuid4().hex[:4]}")
    assert L.call("POST", V1 + "/unlink", acc2)[0] == 200
    pan = k3
    stp, js, _ = L.call("POST", V1 + "/panic", pan)
    assert stp == 200, (stp, js)
    relock(L, UL)
    k3 = L.link("owner", f"sec2-k3-{uuid.uuid4().hex[:4]}")
    # d1: another company's website session; d2: a link row of another company (lab-made: the API links home only)
    from services.owner_app import sha

    other_user = L.db.users.find_one({"company_id": t.other_co, "is_active": True})
    import subprocess

    import requests

    def other_session() -> str:  # d1: a fresh website session of another company (minted per route: they expire)
        mint = subprocess.run([sys.executable, "tools/mint_test_session.py", "--email", other_user["email"], "--minutes", "60",
                               "--reason", "sec2 lab"], capture_output=True, text=True, env={**os.environ, "DB_NAME": a.db}, check=False)  # fmt: skip
        rt = json.loads(mint.stdout[mint.stdout.index("{") :]).get("kkt_rt")
        return requests.post(L.B + "/api/auth/refresh", json={"refresh_token": rt}, timeout=60).json()["access_token"]

    d2 = "sec2-other-" + uuid.uuid4().hex
    L.db.owner_app_links.delete_many({"device_id": "sec2-other-dev"})
    L.db.owner_app_links.insert_one({"id": str(uuid.uuid4()), "company_id": t.other_co, "user_id": other_user["id"],
                                     "key_hash": sha(d2), "poll_hash": sha(d2 + "-poll"), "status": "linked", "device_id": "sec2-other-dev",
                                     "device_name": "sec2 other", "person": other_user.get("name")})  # fmt: skip
    # q: Sales with no website right but the phone link itself
    sales_role = L.db.roles.find_one({"id": L.user("sales")["role_id"]})
    from oa2_common import LINK

    L.phone["admin"] = "9000000099"
    L.pin_login(L.user("admin"), L.phone["admin"])
    L.tick("sales", drop=tuple(set(sales_role["permissions"]) - {LINK}))
    # p: the one-project person holds every right (lab role edit), so only the project scope can refuse
    L.tick("partner", add=tuple(L.db.roles.find_one({"id": L.user("admin")["role_id"]})["permissions"]))
    rows = []
    sel = [R for R in routes if not a.only or a.only in R["path"]]
    keep = Path(a.rows) if a.rows else None
    if keep:
        keep.mkdir(parents=True, exist_ok=True)
    for R in sel:
        f = keep / (re.sub(r"[^A-Za-z0-9]+", "_", f"{R['method']} {R['path']}") + ".json") if keep else None
        if f and f.exists():  # finished before a restart (its rows were measured on an earlier fresh copy)
            rows += json.loads(f.read_text())
            continue
        got = matrix_one(L, M, R, owner, k2, acc2, pan, other_session(), d2)
        rows += got
        if f:
            f.write_text(json.dumps(got, default=str))
        with open(a.out + ".jsonl", "a") as fh:
            fh.write("".join(json.dumps(r, default=str) + "\n" for r in got))
        print(R["method"], R["path"], sum(r["ok"] for r in rows if r["route"].endswith(R["path"])), file=sys.stderr)
    rows += lock_all(L, M, sel, owner) + rate_all(L, M, sel, k3)
    L.cache.clear()  # the controls get their own fixtures: a probe's legitimate first call may have used up a cached one
    L.control = True
    for R in sel:  # the control: a fresh valid request with a fresh stamp, as the website would
        if R["lane"] != "open" and not R["path"].endswith(("/panic", "/unlink")):
            unlock = R["path"].endswith(
                "/unlock"
            )  # its control is the PIN unlock itself (no recipe: the PIN is the body)
            path, body, raw = (R["path"], {"pin": PIN}, None) if unlock else recipe(L, R, t.P1)
            if R["stamp"]:
                stamp(L, owner)
            st, code, _r = send_paced(L, R["method"], path, owner, body, raw)
            ok = 200 <= st < 300  # a refusal only proves something when the same request without the attack succeeds
            rows.append({"route": f"{R['method']} {R['path']}", "class": "control", "status": st, "code": code, "writes": [],
                         "ok": ok, **({} if ok else {"answer": _r.text[:300]})})  # fmt: skip
    rows += range_rows(L)
    bad = [r for r in rows if not r["ok"]]
    out = {"table": table, "routes": routes, "idle_writes": sorted({f"{e['coll']}:{e['op']}" for e in idle}),
           "na": {f"{R['method']} {R['path']}": na(R) for R in sel}, "probes": len([r for r in rows if r["class"] != "control"]),
           "failed": bad, "rows": rows, "PASS": not bad}  # fmt: skip
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(
        json.dumps(
            {k: v for k, v in out.items() if k in ("table", "probes", "PASS")} | {"failed": len(bad)}, default=str
        )
    )


def matrix_one(L, M, R, owner, k2, acc2, pan, d1, d2) -> list:
    t, m, skip, rows = L.T, R["method"], na(R), []
    t.used.clear()

    def go(cls, fn, pre=None):
        if cls not in skip:
            rows.append(probe(L, M, R, cls, fn, pre))

    if R["lane"] == "open":  # POST /link: shape + the IP limit only
        body = {
            "company_code": L.code,
            "phone": L.phone["owner"],
            "pin": PIN,
            "device_id": f"sec2-{uuid.uuid4().hex[:8]}",
            "device_name": "sec2",
        }
        go("k1", lambda _: send(L, m, R["path"], None, {**body, "pad": "x" * BIG}, idem=False, hdr=ip()))
        go("k2", lambda _: send(L, m, R["path"], None, {**body, "pad": "x" * BIG}, idem=False, chunked=True, hdr=ip()))
        go(
            "l",
            lambda _: send(
                L, m, R["path"], None, None, json.dumps(body).encode(), idem=False, ctype="text/plain", hdr=ip()
            ),
        )
        go("m", lambda _: send(L, m, R["path"], None, {**body, **SENT}, idem=False, hdr=ip()))
        fix = ip()

        def fill():
            for _ in range(10):
                send(
                    L,
                    m,
                    R["path"],
                    None,
                    {
                        **body,
                        "phone": f"90000{uuid.uuid4().int % 10**5:05d}",
                        "device_id": f"sec2-{uuid.uuid4().hex[:8]}",
                    },  # an unknown phone: no PIN spent
                    idem=False,
                    hdr=fix,
                )

        go(
            "o",
            lambda _: send(
                L, m, R["path"], None, {**body, "device_id": f"sec2-{uuid.uuid4().hex[:8]}"}, idem=False, hdr=fix
            ),
            fill,
        )
        return rows
    dev = R["lane"] == "device"
    if dev and R["path"].endswith(("/unlink", "/panic")):  # a throwaway Super Admin phone: the main keys must live on
        owner = L.link("admin", f"sec2-throw-{uuid.uuid4().hex[:6]}")
    if dev:
        name = R["path"].rsplit("/", 1)[1]
        body0 = {"pin": PIN} if name == "unlock" else None
        mk = lambda p=None, fresh=True: (R["path"], body0, None)
    else:
        mk = lambda p=None, fresh=True: recipe(L, R, p or t.P1, fresh)
    path, body, raw = mk(fresh=False)
    for cls, key in (
        ("a", None),
        ("b", "garbage-" + uuid.uuid4().hex),
        ("c1", acc2),
        ("c2", pan),
        ("d1", d1),
        ("d2", d2),
    ):
        go(cls, lambda _, key=key: send(L, m, path, key, body, raw))
    if R["stamp"]:
        go("e", lambda _: send(L, m, path, owner, body, raw), lambda: unstamp(L, owner))
        go("f", lambda _: send(L, m, path, owner, body, raw), lambda: stamp(L, owner, 130))

        def spend():  # the stamp is taken by a whole valid attempt (it reaches the handler); then a fresh valid request
            stamp(L, owner)
            send(L, m, path, owner, body, raw)
            return mk()

        go("g", lambda c: send(L, m, c[0], owner, c[1], c[2]), spend)
        go("h", lambda _: send(L, m, path, owner, body, raw), lambda: (unstamp(L, owner), stamp(L, k2)))
    go("i", lambda _: send(L, m, path, owner, body, raw, idem=False))

    def first():  # the first answer under a key (a valid request: it may be a real write, the key keeps it)
        p2, b2, r2 = mk()
        key = uuid.uuid4().hex
        if R["stamp"]:
            stamp(L, owner)
        st1 = send(L, m, p2, owner, b2, r2, idem=key)[:2]
        other = other_body(b2)
        return p2, other if r2 is None else None, None if r2 is None else r2 + b"y", key, st1

    go("j", lambda c: send(L, m, c[0], owner, c[1], c[2], idem=c[3]), first)
    big = {**(body or {}), "pad": "x" * BIG}
    over = PART_OVER if raw else BIG  # a part route's real limit is the 5 MB part (UPL1), not the 2 MB body cap
    go("k1", lambda _: send(L, m, path, owner, None if raw else big, (raw + b"x" * over) if raw else None))
    go(
        "k2",
        lambda _: send(L, m, path, owner, None if raw else big, (raw + b"x" * over) if raw else None, chunked=True),
    )
    if body is not None:
        go("l", lambda _: send(L, m, path, owner, None, json.dumps(body).encode(), ctype="text/plain"))

    def fresh_for(key, p=None):
        def pre():
            got = mk(p)
            if R["stamp"]:
                stamp(L, key)
            return got

        return pre

    if not (dev and R["path"].endswith(("/unlink", "/panic"))):
        go(
            "m",
            lambda c: send(L, m, c[0], owner, {**SENT, **(c[1] or {}), "company_id": t.other_co}, c[2]),
            fresh_for(owner),
        )
    if not dev:
        go("p", lambda c: send(L, m, c[0], L.key["partner"], c[1], c[2]), fresh_for(L.key["partner"], t.P2))
    go(
        "q",
        lambda _: send(L, m, path, L.key["sales"], body, raw),
        (lambda: stamp(L, L.key["sales"])) if R["stamp"] else None,
    )
    return rows


def lock_all(L, M, sel, owner) -> list:
    """n: the company locked (the lock code at sign-in); every route → 409 LOCKED, nothing written; then unlocked."""
    reqs = []
    for R in sel:
        if R["lane"] == "open":
            reqs.append((R, R["path"], {"company_code": L.code, "phone": L.phone["owner"], "pin": PIN,
                                        "device_id": f"sec2-{uuid.uuid4().hex[:8]}", "device_name": "sec2"}, None, None))  # fmt: skip
        elif R["lane"] == "device":
            name = R["path"].rsplit("/", 1)[1]
            reqs.append((R, R["path"], {"pin": PIN} if name == "unlock" else None, None, owner))
        else:
            reqs.append((R, *recipe(L, R, L.T.P1, fresh=False), owner))
    stamp(L, owner)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": LK})
    rows = [probe(L, M, R, "n", lambda _, R=R, p=p, b=b, r=r, k=k: send(L, R["method"], p, k, b, r, idem=R["idem"] or False,
                                                                          hdr=ip() if R["lane"] == "open" else None))
            for R, p, b, r, k in reqs]  # fmt: skip
    relock(L, UL)
    return rows


def rate_all(L, M, sel, k3) -> list:
    """o: the phone's bucket full in this minute (writer lane 30 / min, reader lane 120 / min); then each route → 429."""
    rows, wr = [], [R for R in sel if R["lane"] in ("writer", "reader")]
    reqs = [(R, *recipe(L, R, L.T.P1, fresh=False)) for R in wr]

    def fill() -> int:  # at a fresh minute, so the fill and the next probes share one window
        while time.time() % 60 > 5:
            time.sleep(1)
        for _ in range(31):
            send(L, "POST", S + "/waivers/no-such-id/reject", k3, {"reason": "fill"})
        for _ in range(121):
            L.call("GET", V1 + "/catalog", k3)
        return int(time.time() // 60)

    m = fill()
    for R, p, b, r in reqs:
        if int(time.time() // 60) != m or time.time() % 60 > 40:  # the bucket is per minute: full again in this one
            m = fill()
        if R["stamp"]:
            stamp(L, k3)
        rows.append(probe(L, M, R, "o", lambda _, R=R, p=p, b=b, r=r: send(L, R["method"], p, k3, b, r)))
    return rows


if __name__ == "__main__":
    main()
