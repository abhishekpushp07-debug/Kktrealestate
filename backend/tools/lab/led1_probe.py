"""LED1 on fresh copies (a one-node replica set for the transaction path; a standalone copy for the declared limit).
probe: while services.ledger.rebuild(bid) loops on one booking (what any write on it triggers), the readers of that
       booking's money are read again and again; each answer must equal its quiet answer (0 empty, 0 partial):
       the receipt PDF, the website ledger, the app booking read + its demands + ledger, one Universal run.
speed: p95 of rebuild over N bookings, in this process (run once with the old tree on PYTHONPATH, once with the new).
twin:  5 kinds of writes that rebuild (payment, cancel, transfer, waiver approve, other-charge demand) on fixed bookings,
       then each booking's ledger rows + summary, normalised (cmp two runs of it: old vs new server, twin copies).
python tools/lab/led1_probe.py probe|speed|twin --base URL --db DB --out F.json   ·  led1_probe.py cmp A B"""

import argparse
import asyncio
import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka5a_lab import TODAY, setup
from bkal2_lab import share_of
from oa2_common import V1

if os.environ.get("TREE"):  # the tree whose services this process runs (rebuild = that code), ahead of the lab's own
    sys.path.insert(0, os.environ["TREE"] + "/backend")
    for m in [m for m in sys.modules if m.split(".")[0] in ("services", "db", "uow", "core")]:
        del sys.modules[m]

VOL = {"id", "created_at", "updated_at", "ledger_rebuilt_at", "posted_at", "computed_at", "seq_id", "_id", "at", "ts"}


def norm(x):
    if isinstance(x, dict):
        return {k: norm(v) for k, v in sorted(x.items()) if k not in VOL and not k.endswith("_at")}
    if isinstance(x, list):
        return [norm(v) for v in x]
    return x


def h(x) -> str:
    return hashlib.sha256(
        x if isinstance(x, bytes) else json.dumps(norm(x), sort_keys=True, default=str).encode()
    ).hexdigest()[:16]


def loop_rebuild(bid, stop, box):
    from services.ledger import rebuild

    async def go():
        import uow

        await uow.detect_transaction_support()  # this process uses transactions where the copy has them
        n, t = 0, []
        while not stop.is_set():
            t0 = time.perf_counter()
            await rebuild(bid)
            t.append(time.perf_counter() - t0)
            n += 1
        box["n"], box["t"] = n, t

    asyncio.run(go())


def probe(L, a):
    pay = L.db.payments.find_one(
        {"company_id": L.home, "status": "Cleared", "receipt_number": {"$ne": None}}, sort=[("id", 1)]
    )
    pid, bid = pay["id"], pay["booking_id"]
    tok = L.tok["owner"]
    meta = L.call("GET", "/api/universal/meta", tok)[1]
    preset = (
        next(iter(meta.get("presets") or {}), None)
        if isinstance(meta.get("presets"), dict)
        else (meta.get("presets") or [{}])[0].get("key")
    )
    readers = {
        "db_rows": lambda: L.db.ledger_entries.count_documents(
            {"booking_id": bid}
        ),  # any uncached reader (no cache stamp)
        "receipt_pdf": lambda: (
            L.s.get(
                L.B + f"/api/payments/{pid}/receipt.pdf", headers={"Authorization": "Bearer " + tok}, timeout=60
            ).content
        ),
        "web_ledger": lambda: L.call("GET", f"/api/bookings/{bid}/ledger", tok)[1],
        "app_booking": lambda: L.call("GET", V1 + f"/sales/bookings/{bid}", L.key["owner"])[1],
        "app_demands": lambda: L.call("GET", V1 + f"/sales/bookings/{bid}/demands", L.key["owner"])[1],
        "app_ledger": lambda: L.call("GET", V1 + f"/sales/bookings/{bid}/ledger", L.key["owner"])[1],
        "universal": lambda: {
            k: v
            for k, v in L.call("POST", "/api/universal/run", tok, {"preset": preset, "filters": {}})[1].items()
            if k not in ("stamp", "ms", "estimate")
        },  # the figures (stamp = cache revs, ms = timing)
    }
    quiet = {k: {h(f()) for _ in range(5)} for k, f in readers.items()}
    stop, box = threading.Event(), {}
    t = threading.Thread(target=loop_rebuild, args=(bid, stop, box))
    t.start()
    time.sleep(0.5)
    busy = {k: [h(f()) for _ in range({"receipt_pdf": 60, "db_rows": 3000}.get(k, 30))] for k, f in readers.items()}
    stop.set()
    t.join()
    out = {k: {"quiet_hashes": len(quiet[k]), "busy_reads": len(v), "busy_hashes": len(set(v)),
               "off_quiet": sum(1 for x in v if x not in quiet[k])} for k, v in busy.items()}  # fmt: skip
    import services.ledger as led

    return {"booking": bid, "payment": pid, "rebuild_code": led.__file__, "rebuilds": box.get("n"), "readers": out,
            "PASS": all(r["quiet_hashes"] == 1 and r["off_quiet"] == 0 for r in out.values())}  # fmt: skip


def speed(L, a):
    from services.ledger import rebuild

    ids = [
        b["id"]
        for b in L.db.bookings.find({"company_id": L.home, "status": "Active"}, {"id": 1})
        .sort("id", 1)
        .limit(int(os.environ.get("N", "120")))
    ]

    async def go():
        import uow

        await uow.detect_transaction_support()
        t = []
        for bid in ids:
            t0 = time.perf_counter()
            await rebuild(bid)
            t.append(time.perf_counter() - t0)
        return t

    t = sorted(asyncio.run(go()))
    import uow

    return {
        "mode": uow.STATE["mode"],
        "n": len(t),
        "p50_ms": round(t[len(t) // 2] * 1000, 1),
        "p95_ms": round(t[int(len(t) * 0.95)] * 1000, 1),
    }


def twin(L, a):
    act = list(
        L.db.bookings.find({"company_id": L.home, "status": "Active", "billing_rule": "p5_first"}, {"_id": 0})
        .sort("id", 1)
        .limit(12)
    )
    calls = []
    b = act[0]
    calls.append(("payment", L.web("/payments", "owner", {"booking_id": b["id"], "payment_date": TODAY, "amount": 15000,
                  "payment_mode_id": L.modes["NEFT_RTGS"], "bank_account_id": L.bank, "payment_category": "Account",
                  "instrument": {"number": "LED1T0001", "date": TODAY, "bank_name": "HDFC"}})[:2]))  # fmt: skip
    calls.append(
        ("cancel", L.web(f"/bookings/{act[1]['id']}/cancel", "owner", {"reason": "led1 twin", "refund": 0})[:2])
    )
    f = L.db.flats.find_one({"block_id": act[2]["block_id"], "status": "Available"}, sort=[("id", 1)])
    calls.append(
        (
            "transfer",
            L.web(
                f"/bookings/{act[2]['id']}/transfer",
                "owner",
                {"new_flat_id": f["id"], "reason": "led1 twin", "price_handling": "keep_agreement"},
            )[:2],
        )
    )
    st, w, _ = L.web(
        "/waivers",
        "accounts",
        {"booking_id": act[3]["id"], "target": share_of(L, act[3]["id"], 200), "amount": 200, "reason": "led1"},
    )
    calls.append(("waiver_request", (st, None)))
    calls.append(("waiver_approve", L.web(f"/waivers/{(w or {}).get('id')}/approve", "owner", {})[:2]))
    import datetime as dt

    as_of = (dt.date.fromisoformat(TODAY) + dt.timedelta(days=400)).isoformat()
    calls.append(
        ("demand", L.call("POST", f"/api/admin/run-dues?as_of={as_of}", L.tok["owner"])[:2])
    )  # raises due instalments
    time.sleep(5)
    ids = [x["id"] for x in act[:5]]
    state = {i: {"ledger": list(L.db.ledger_entries.find({"booking_id": i}, {"_id": 0}).sort("seq", 1)),
                 "summary": (L.db.bookings.find_one({"id": i}, {"summary": 1}) or {}).get("summary")} for i in ids}  # fmt: skip
    state["every_booking"] = {b["id"]: [b.get("summary"), L.db.ledger_entries.count_documents({"booking_id": b["id"]})]
                              for b in L.db.bookings.find({"company_id": L.home}, {"_id": 0, "id": 1, "summary": 1})}  # fmt: skip
    return {
        "calls": [(k, s, (j or {}).get("code") if isinstance(j, dict) else None) for k, (s, j) in calls],
        "state": norm(state),
    }


def cmp(a, b):
    A, B = json.loads(Path(a).read_text()), json.loads(Path(b).read_text())
    d = [
        i
        for i in A["state"]
        if json.dumps(A["state"][i], sort_keys=True) != json.dumps(B["state"].get(i), sort_keys=True)
    ]
    print(
        json.dumps(
            {
                "calls_A": A["calls"],
                "calls_B": B["calls"],
                "bookings": len(A["state"]),
                "differ": d,
                "PASS": not d and A["calls"] == B["calls"],
            }
        )
    )


def main():
    if sys.argv[1] == "cmp":
        return cmp(sys.argv[2], sys.argv[3])
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only (refuses the preview)
    L = setup(a)
    out = {"probe": probe, "speed": speed, "twin": twin}[a.part](L, a)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out if a.part != "twin" else {"calls": out["calls"]}, default=str)[:1500])


if __name__ == "__main__":
    main()
