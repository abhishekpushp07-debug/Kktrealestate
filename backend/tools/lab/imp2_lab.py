"""phase-imp2 on two identical live-like copies (/root/ka/tools/imp2_run.sh; fake storage only). Lab copy writes:
PIN, a phone link, flat prices.
- run: on copy I the import-first sequence (CSV preview → confirm at P1, then manual P2, then manual P1); on copy M the
  manual-first one (manual P1, P2, P1) — the same 10 Available flats (ids equal on both copies). After each step: the
  flat doc, GET /flats/{id}, GET /flats/{id}/pricing (price screen), POST /bookings/breakdown-preview (booking price
  card, BKA3c path), POST /flat-cost/{id}/price, and the owner-app cost sheet.
- cmp (Q-1530): every difference between the two copies, per step and reader.
- census: flats on the copy priced by import (an "Imported price" breakup line).
python tools/lab/imp2_lab.py run --base URL --db DB --mode import|manual --out F.json
python tools/lab/imp2_lab.py cmp --base I.json --db M.json --out F.json"""

import argparse
import io
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab, diffs, norm

DROP = {"_id", "updated_at", "request_id", "audit_id"}


def flats(L) -> list[dict]:
    busy = max(L.db.bookings.distinct("project_id", {"company_id": L.home}),
               key=lambda p: L.db.bookings.count_documents({"project_id": p}))  # fmt: skip
    q = {"company_id": L.home, "project_id": busy, "status": "Available", "price_paise": {"$gt": 0}}
    return list(L.db.flats.find(q, {"_id": 0}).sort("id", 1).limit(10))


def web(L, m, path, body=None):
    st, js, _ = L.call(m, "/api" + path, L.tok["owner"], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
    return st, js


def manual(L, f, rupees):
    v = L.db.flats.find_one({"id": f["id"]}, {"version": 1}).get("version")
    return web(L, "PATCH", f"/flats/{f['id']}", {"price": rupees, "version": v})


def imported(L, fs, prices):
    csv = "flat_number,price,rate_per_sqft\n" + "".join(f"{f['flat_number']},{prices[f['id']]},\n" for f in fs)
    r = L.s.post(f"{L.B}/api/imports/flat-pricing/preview", params={"project_id": fs[0]["project_id"]},
                      headers={"Authorization": f"Bearer {L.tok['owner']}"},
                      files={"file": ("p.csv", io.BytesIO(csv.encode()), "text/csv")}, timeout=60)  # fmt: skip
    p = r.json()
    assert r.status_code == 200 and not p.get("errors"), (r.status_code, str(p)[:300])
    return web(L, "POST", f"/imports/flat-pricing/confirm?confirm_token={p['confirm_token']}")


def read(L, f) -> dict:
    doc = L.db.flats.find_one({"id": f["id"]}, {"_id": 0})
    price = (doc.get("price_paise") or 0) / 100
    return {
        "doc": doc,
        "flat": web(L, "GET", f"/flats/{f['id']}"),
        "price_screen": web(L, "GET", f"/flats/{f['id']}/pricing"),
        "price_card": web(L, "POST", "/bookings/breakdown-preview", {"flat_id": f["id"], "agreement_value": price}),
        "flat_cost_price": web(L, "POST", f"/flat-cost/{f['id']}/price", {}),
        "app_cost_sheet": L.app(f"/flats/{f['id']}/present/cost-sheet", "owner", {}, pin=False)[:2],
    }


def run(a) -> dict:
    L = BookLab(a.base, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(("owner",))
    L.key = {"owner": L.link("owner", "imp2-owner")}
    fs = flats(L)
    p1 = {f["id"]: round(f["price_paise"] / 100 + 12345.67, 2) for f in fs}
    p2 = {f["id"]: round(p1[f["id"]] + 50000, 2) for f in fs}
    steps, census = [], L.db.flats.count_documents({"price_breakup.label": "Imported price"})
    if a.mode == "import":
        steps.append({"step": "1 import P1", "answer": imported(L, fs, p1)[0]})
    else:
        steps.append({"step": "1 manual P1", "answer": [manual(L, f, p1[f["id"]])[0] for f in fs]})
    steps[-1]["reads"] = {f["id"]: read(L, f) for f in fs}
    for name, prices in (("2 manual P2", p2), ("3 manual P1 again", p1)):
        steps.append({"step": name, "answer": [manual(L, f, prices[f["id"]])[0] for f in fs]})
        steps[-1]["reads"] = {f["id"]: read(L, f) for f in fs}
    return {"mode": a.mode, "flats": [f["id"] for f in fs], "imported_before_lab": census, "steps": steps}


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in DROP}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def cmp(a) -> dict:
    I, M = (json.loads(Path(f).read_text()) for f in (a.base, a.db))
    out, n = [], 0
    for si, sm in zip(I["steps"], M["steps"], strict=True):
        for fid in I["flats"]:
            for reader in si["reads"][fid]:
                n += 1
                d = diffs(norm(strip(si["reads"][fid][reader]), {}), norm(strip(sm["reads"][fid][reader]), {}))
                if d:
                    out.append({"step": sm["step"][2:], "flat": fid, "reader": reader, "diff": d[:8]})
    kinds: dict = {}
    for x in out:
        k = f"{x['step']} · {x['reader']}"
        kinds[k] = kinds.get(k, 0) + 1
    return {"comparisons": n, "differences": len(out), "by_step_reader": kinds, "examples": out[:12],
            "imported_before_lab": [I["imported_before_lab"], M["imported_before_lab"]], "PASS": not out}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("run", "cmp"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="manual")
    a = ap.parse_args()
    if a.part == "run":
        from tools._env import bind_db

        bind_db(a.db)
    R = globals()[a.part](a)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("steps", "examples")}, default=str)[:3000])


if __name__ == "__main__":
    main()
