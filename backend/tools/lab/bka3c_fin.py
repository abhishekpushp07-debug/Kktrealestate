"""phase-bka3c Q-1471 on two scratch copies of one lab copy (run by /root/ka/tools/bka3c_fin.sh, fake storage only):
- book: the same 15 bookings (same flats, customers, inputs, in the same order) made on the website on copy W and on
  the app (after /unlock) on copy A; writes each booking's demand schedule (per booking, the posted demand rows);
- universal: every Universal preset / section / report as the Owner (the Universal tie-out), normalised;
- cmp: per-booking demand schedules and the Universal dumps of W and A, 0 differences = pass.
The FIN golden of both copies is diffed by tools/fin_golden.py --diff (noise: W dumped twice).
python tools/lab/bka3c_fin.py book --base URL --db DB --via web|app --out F.json
python tools/lab/bka3c_fin.py universal --base URL --db DB --out F.json
python tools/lab/bka3c_fin.py cmp W.json A.json
python tools/lab/bka3c_fin.py fin FIN_W.json.gz FIN_A.json.gz FIN_W2.json.gz"""

import argparse
import gzip
import json
import random
import re
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka3c_lab import BookLab, diffs, inputs, norm


def setup(a) -> BookLab:
    L = BookLab(a.base, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(("owner", "accounts", "sales"))
    L.key = {w: L.link(w, f"bka3cf-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner", "sales")}
    return L


def book(L, via) -> dict:
    q = {"company_id": L.home, "status": "Available", "is_active": True, "cost_ready": True, "price_paise": {"$gt": 0}}
    flats = [f for f in L.db.flats.find(q, {"_id": 0}).sort("id", 1) if f.get("saleable_sqft")][:15]
    cust = [c["id"] for c in L.db.customers.find({"company_id": L.home, "is_active": True}, {"id": 1}).sort("id", 1)]
    plans = {}
    for f in flats:
        ids = [
            x["payment_plan_id"]
            for x in L.db.payment_plan_assignments.find(
                {
                    "project_id": f["project_id"],
                    "is_active": True,
                    "$or": [{"block_id": f["block_id"]}, {"block_id": None}],
                }
            )
        ]
        plans[f["block_id"]] = sorted(p["id"] for p in L.db.payment_plans.find({"id": {"$in": ids}, "is_active": True}))
    import bka3c_lab

    bka3c_lab.R = random.Random(1471)  # the same plan picks on both copies
    users, out = {"sales": L.user("sales")["id"]}, {}
    for i, f in enumerate(flats):
        body = {**inputs(L, i, f, plans, users), "flat_id": f["id"], "customer_id": cust[i * 7 % len(cust)]}
        who = "sales" if i % 5 == 0 else "owner"
        st, js, _ = L.app("/bookings", who, body) if via == "app" else L.web("/bookings", who, body)
        row = {"status": st, "code": js.get("code")}
        if st == 201:
            b = L.db.bookings.find_one({"id": js["id"]}, {"_id": 0})
            m = {b["id"]: b["booking_number"]}
            dem = sorted(L.db.demands.find({"booking_id": b["id"]}, {"_id": 0}), key=lambda d: json.dumps(
                [d.get("due_date"), d.get("demand_number"), d.get("title"), d.get("amount_paise")], default=str))  # fmt: skip
            row |= {"booking_number": b["booking_number"], "demands": norm(dem, m)}
        out[f["flat_number"] + " " + f["id"][:8]] = row
    return out


def universal(L) -> dict:
    tok, out = L.tok["owner"], {}
    meta = L.call("GET", "/api/universal/meta", tok)[1]
    for pk in meta.get("presets", {}):
        out[f"run:{pk}"] = L.call("POST", "/api/universal/run", tok, {"preset": pk, "filters": {}})[1]
    for s in meta.get("sections", []):
        out[f"section:{s['key']}"] = L.call("POST", "/api/universal/run", tok, {"sections": [s["key"]], "filters": {}})[
            1
        ]
    for k in ("company-summary", "tower-complete", "dues-list", "method-analysis"):
        out[f"report:{k}"] = L.call("POST", f"/api/universal/reports/{k}", tok, {"filters": {}})[1]
    out["hub-figures"] = L.call("GET", "/api/universal/hub-figures", tok)[1]
    return norm(out, {})


def canon(x):
    """Universal rows: order-free (ties in a sort fall either way), the new bookings' ids by their (equal) numbers,
    the run time (ms) off."""
    if isinstance(x, dict):
        x = {k: v for k, v in x.items() if k not in ("booking_id", "ms")}
        if isinstance(x.get("stamp"), str):  # the data stamp: the counts must match; its tail is the copy's last _id
            x["stamp"] = x["stamp"].split(":")[0]
        return {k: canon(v) for k, v in x.items()}
    if isinstance(x, list):
        v = [canon(y) for y in x]  # rows sorted; a row's own cells (scalars) keep their order
        if any(isinstance(z, dict | list) for z in v):
            return sorted(v, key=lambda z: json.dumps(z, sort_keys=True, default=str))
        return v
    return x


def ids(x, m):
    if isinstance(x, dict):
        if isinstance(x.get("booking_id"), str) and isinstance(x.get("booking"), str):
            m[x["booking_id"]] = x["booking"]
        for v in x.values():
            ids(v, m)
    elif isinstance(x, list):
        for v in x:
            ids(v, m)
    return m


def fin_load(f):
    """A FIN golden dump with every booking id written as its booking number (twins' numbers are equal)."""
    with gzip.open(f) as g:
        t = g.read().decode()
    for k, v in ids(json.loads(t), {}).items():
        t = t.replace(k, v)
    return canon(json.loads(t))


def fin(w, a, w2) -> dict:
    """Q-1471 FIN golden, W vs A and W vs W again (noise). A tie: "oldest bill" picks one of a booking's two demands
    with the same due date (the same rows on both copies); such a difference is listed, not counted."""
    W, A, W2 = fin_load(w), fin_load(a), fin_load(w2)
    d, noise = diffs(W, A, "fin"), diffs(W, W2, "fin")
    ties = {tuple(sorted(re.findall(r"DM-\d+-\d+", x))) for x in d}
    tie = [x for x in d if re.search(r"DM-\d+-\d+ ≠ DM-\d+-\d+$", x)]
    return {"responses": len(W), "differences": [x for x in d if x not in tie], "oldest_bill_ties": sorted(ties),
            "n_tie_lines": len(tie), "noise": len(noise)}  # fmt: skip


def cmp(w, a) -> dict:
    W, A = json.loads(Path(w).read_text()), json.loads(Path(a).read_text())
    d = diffs(W["book"], A["book"], "book") + diffs(canon(W["universal"]), canon(A["universal"]), "universal")
    made = sum(1 for r in W["book"].values() if r["status"] == 201)
    n_dem = sum(len(r.get("demands") or []) for r in W["book"].values())
    return {"PASS": not d and made > 0, "bookings": made, "demand_rows": n_dem, "universal_keys": len(W["universal"]),
            "differences": d[:200], "n_differences": len(d)}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["book", "universal", "cmp", "fin"])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--base")
    ap.add_argument("--db")
    ap.add_argument("--via", choices=["web", "app"])
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.mode in ("cmp", "fin"):
        r = cmp(*a.files) if a.mode == "cmp" else fin(*a.files)
        r["PASS"] = r.get("PASS", not r["differences"] and not r.get("noise"))
        print(json.dumps(r, indent=1, default=str))
        sys.exit(0 if r["PASS"] else 1)
    L = setup(a)
    p = Path(a.out)
    o = json.loads(p.read_text()) if p.exists() else {}
    o[a.mode] = book(L, a.via) if a.mode == "book" else universal(L)
    o[f"{a.mode}_at"] = datetime.now(UTC).isoformat()
    p.write_text(json.dumps(o, indent=1, default=str))
    print(
        a.mode, a.via or "", {k: v.get("status") for k, v in o[a.mode].items()} if a.mode == "book" else len(o[a.mode])
    )


if __name__ == "__main__":
    main()
