"""phase-bka3d freshness after writes (uncached wrappers; the answer cache was dropped) on a scratch copy. For each write
path, a booking's answers are asked first (each twice), then the write, then the very next app answers (detail, ledger,
bundle, list) must equal the website's byte for byte:
website route (customer edit), owner-app write (customer edit), receipt, ledger rebuild, a job from another process
(the hold-expiry sweep, the daily dues engine, overdue reminders, and a job-style write through the database layer), an import, booking create (its
documents after commit), cancellation with a refund, transfer. Rights: the ledger right taken off → 403 as the
website; a project taken out of scope → 404 as the website. Lock mid-session → 409 at once; unlock → equal again.
python tools/lab/bka3d_fresh.py --base URL --db DB --out F.json"""

import argparse
import asyncio
import io
import json
import sys
import time
import uuid
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bka3d_lab as B
from bka3c_lab import BookLab, priced_pool
from oa2_common import V1

LOOP = asyncio.new_event_loop()  # one loop for the lab process's database-layer writes (motor binds to it)
ROUTES = {"/detail": ("", ("demands", "payments")), "/ledger": ("/ledger", ("rows",)),
          "/bundle": ("/bundle", B.LISTS["/bundle"])}  # fmt: skip


def rights_and_lock(L, run, W, snap, web, b0, home, out):
    """Rights taken away, then the lock, each with the answers kept first."""
    # rights: the ledger right off Sales; a project out of the partner's scope
    snap("sales", b0["id"]), snap("sales", b0["id"])
    L.tick("sales", drop=("finance.ledger.view",))
    a1, w1 = run.app("sales", f"/{b0['id']}/ledger"), run.web("sales", f"/{b0['id']}/ledger")
    L.tick("sales", add=("finance.ledger.view",))
    out["rights: ledger right taken off"] = {"app": [a1[0], a1[1].get("code")], "website": [w1[0], w1[1].get("code")],
                                             "same": B._counts(list(a1)) == B._counts(list(w1))}  # fmt: skip
    pu = L.user("partner")
    pb = L.db.bookings.find_one({"company_id": home, "project_id": {"$in": pu.get("project_scope") or []}}, {"id": 1})
    snap("partner", pb["id"]), snap("partner", pb["id"])
    other = L.db.projects.find_one({"company_id": home, "id": {"$nin": pu.get("project_scope") or []}}, {"id": 1})
    st = W("PATCH", f"/api/users/{pu['id']}", {"project_scope": [other["id"]]})[0]
    time.sleep(0.3)
    a2 = [run.app("partner", f"/{pb['id']}{p}")[0] for p, _ in ROUTES.values()]
    w2 = [run.web("partner", f"/{pb['id']}{p}")[0] for p, _ in ROUTES.values()]
    W("PATCH", f"/api/users/{pu['id']}", {"project_scope": pu.get("project_scope")})
    out["rights: project out of scope"] = {"edit": st, "app": a2, "website": w2, "same": a2 == w2}
    # lock mid-session
    snap("owner", b0["id"]), snap("owner", b0["id"])
    lk = B.lock_check(L, L.key["owner"], b0["id"])
    after, w = snap("owner", b0["id"]), web("owner", b0["id"])
    out["lock mid-session"] = {**lk, "equal_after_unlock": all(
        json.dumps(B._counts(list(after[k])), **B.J) == json.dumps(B._counts(list(w[k])), **B.J) for k in after)}  # fmt: skip
    return a2, lk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = BookLab(a.base, a.db)
    L.people(("owner", "sales", "partner"))
    L.key = {w: L.link(w, f"dev-bka3d-fresh-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner", "sales", "partner")}
    run = B.Run(L, {w: [k] for w, k in L.key.items()})
    out = {}

    def snap(who, bid):
        s = {r: run.parts(who, f"/{bid}{p}", lists) for r, (p, lists) in ROUTES.items()}
        s["list"] = run.parts(who, "", ("items",), {"page_size": 20})
        return s

    def web(who, bid):
        return {**{r: run.web(who, f"/{bid}{p}") for r, (p, _) in ROUTES.items()},
                "list": run.web(who, "", {"page_size": 20})}  # fmt: skip

    def step(name, bid, write, who="owner"):
        before = snap(who, bid)
        snap(who, bid)  # asked twice: kept
        res = write()
        time.sleep(0.3)
        after, w = snap(who, bid), web(who, bid)
        eq = {
            k: json.dumps(B._counts(list(after[k])), **B.J) == json.dumps(B._counts(list(w[k])), **B.J) for k in after
        }
        out[name] = {"write": res, "equal_to_website": all(eq.values()),
                     "unequal": [k for k, v in eq.items() if not v],
                     "answer_changed": [k for k in after if after[k] != before[k]]}  # fmt: skip
        print(name, out[name], flush=True)

    home = L.home
    bks = list(L.db.bookings.find({"company_id": home, "status": "Active"}, {"_id": 0}).sort("id", 1).limit(40))
    b0 = next(b for b in bks if L.db.payments.count_documents({"booking_id": b["id"]}))
    cid = b0["customer_id"]
    mode = L.db.payment_modes.find_one({"name": {"$regex": "^cash", "$options": "i"}}) or L.db.payment_modes.find_one(
        {}
    )
    W = lambda m, p, body=None: L.call(m, p, L.tok["owner"], body, hdr={"Idempotency-Key": uuid.uuid4().hex})[:2]  # noqa: E731

    step("website route: customer edit", b0["id"],
         lambda: W("PATCH", f"/api/customers/{cid}", {"full_name": "Fresh Web Name"})[0])  # fmt: skip
    step("owner-app write: customer edit", b0["id"],
         lambda: L.call("PATCH", f"{V1}/sales/customers/{cid}", L.key["owner"], {"full_name": "Fresh App Name"},
                        hdr={"Idempotency-Key": uuid.uuid4().hex})[0])  # fmt: skip
    step("receipt", b0["id"], lambda: W("POST", "/api/payments", {
        "booking_id": b0["id"], "amount": 1000, "payment_date": date.today().isoformat(), "payment_mode_id": mode["id"],
        "payment_category": "Account", "allocation": "auto"})[0])  # fmt: skip
    step("ledger rebuild", b0["id"], lambda: W("POST", f"/api/bookings/{b0['id']}/recompute")[0])

    def other_process(fn):
        """A job in another process: the lab process writes through the same database layer (another replica)."""

        async def go():
            import core.company_scope as cs

            with cs.use_company(home, "bka3d lab job"):
                return await fn()

        return LOOP.run_until_complete(go())

    def job_write():
        from db import db

        return other_process(lambda: db.customers.update_one({"id": cid}, {"$set": {"full_name": "Fresh Job Name"}}))

    def sweep():
        from services import inventory

        try:
            return str(other_process(inventory.expire_holds))[:200]
        except Exception as e:  # noqa: BLE001 (the run is recorded; the answers are still compared)
            return f"error: {e!r}"[:200]

    step("job (another process): a database-layer write", b0["id"], lambda: str(job_write().modified_count))
    flats = priced_pool(L)
    hf = flats[9]  # lab setup (before the answers are kept): a hold that ran out an hour ago
    L.db.flats.update_one({"id": hf["id"]}, {"$set": {"status": "Hold", "hold": {
        "expires_at": "2026-01-01T00:00:00+00:00", "created_by": L.user("owner")["id"], "reason": "bka3d"}}})  # fmt: skip
    step("job (another process): hold-expiry sweep", b0["id"], sweep)

    def job(fn):
        try:
            return str(other_process(fn))[:200]
        except Exception as e:  # noqa: BLE001 (the run is recorded; the answers are still compared)
            return f"error: {e!r}"[:200]

    from services.dues_engine import run_dues_for_all
    from services.messaging.reminders import run_overdue_reminders

    step("job (another process): daily dues engine (DAILY_DUES)", b0["id"], lambda: job(run_dues_for_all))
    step("job (another process): overdue reminders (_reminders_loop)", b0["id"],
         lambda: job(lambda: run_overdue_reminders(force_window=True)))  # fmt: skip
    pid = L.db.parking_slots.find_one({"company_id": home})["project_id"]

    def imp():  # (flat-pricing confirm 500s on the website itself: IMP1 in the report; parking slots is used)
        csv = f"number,type,level,price\nZZ-{uuid.uuid4().hex[:5]},Basement,B1,300000\n".encode()
        r = L.s.post(L.B + f"/api/imports/parking-slots/preview?project_id={pid}",
                     headers={"Authorization": "Bearer " + L.tok["owner"]},
                     files={"file": ("p.csv", io.BytesIO(csv), "text/csv")}, timeout=120)  # fmt: skip
        tok = (r.json() or {}).get("confirm_token")
        return [r.status_code, tok and W("POST", f"/api/imports/parking-slots/confirm?confirm_token={tok}")[0]]

    step("import (parking slots)", b0["id"], imp)
    cust = [c["id"] for c in L.db.customers.find({"company_id": home, "is_active": True}, {"id": 1}).limit(5)]
    made = {}

    def create(i):
        st, js = W("POST", "/api/bookings", {"flat_id": flats[i]["id"], "customer_id": cust[i],
                                             "booking_date": date.today().isoformat(), "price": {"p5": 0}})  # fmt: skip
        made[i] = js.get("id")
        return st

    step("booking create (+ its documents after commit)", b0["id"], lambda: create(0))
    create(1), create(2)
    time.sleep(2)
    step("cancellation with a refund", made[1], lambda: W("POST", f"/api/bookings/{made[1]}/cancel",
                                                           {"reason": "bka3d fresh", "refund": 1000})[0])  # fmt: skip
    step("transfer", made[2], lambda: W("POST", f"/api/bookings/{made[2]}/transfer",
                                        {"new_flat_id": flats[3]["id"], "reason": "bka3d fresh"})[0])  # fmt: skip

    a2, lk = rights_and_lock(L, run, W, snap, web, b0, home, out)
    steps = [v for k, v in out.items() if "equal_to_website" in v]
    out["PASS"] = (all(v["equal_to_website"] for v in steps)
                   and out["rights: ledger right taken off"]["same"] and out["rights: ledger right taken off"]["app"][0] == 403
                   and out["rights: project out of scope"]["same"] and set(a2) == {404}
                   and set(lk["locked"]) == {409} and out["lock mid-session"]["equal_after_unlock"])  # fmt: skip
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"PASS": out["PASS"]}))
    return 0 if out["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
