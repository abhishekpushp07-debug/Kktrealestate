"""3J REQ-419 / REQ-421: old-model bookings keep every figure. Dump on the pre-3J code and on the 3J code, each on its own
copy of the same old-model DB, then diff — the only allowed changes are the REQ-441 labels and the REQ-440 three totals.
  python tools/equiv_3j_oldmodel.py dump <db> <out.json>      (run from the old worktree and from /app/backend)
  python tools/equiv_3j_oldmodel.py diff old.json new.json"""

import asyncio
import json
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NEW_KEYS = {
    "three_totals",
    "total_deal_value",
    "total_agreement_value",
    "total_p5",
    "booking",
    "price_model",
    "pricing_model_label",
}
DROP = {"generated_at", "stamp", "took_ms", "request_id", "hours_left", "computed_at", "business_hour", "data_age_s"}
DROP |= {"greeting_date", "updated_at", "card"}


def _freeze_clock():
    """Both sides read the same "now" (follow-up overdue, ageing hours…), so only code differences can show."""
    from datetime import UTC, datetime

    from services import clock

    fixed = datetime.fromisoformat(os.environ.get("EQUIV_NOW", "2026-11-21T10:30:00+00:00"))
    clock.now = lambda tz=UTC: fixed.astimezone(tz) if tz is not None else fixed.replace(tzinfo=None)


async def dump(dbname: str, path: str):
    sys.path.insert(0, os.getcwd())
    os.environ["DB_NAME"] = dbname
    _freeze_clock()
    from tools.equiv_3i import dump as d3i

    await d3i(dbname, path + ".reports")
    from db import db
    from deps import create_access_token
    from server import app

    logging.disable(logging.CRITICAL)
    import httpx

    u = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    h = {"Authorization": f"Bearer {create_access_token(u)}"}
    ids = await db.bookings.distinct("id", {"company_id": u["company_id"]})
    out = json.load(open(path + ".reports"))
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://p", timeout=300) as c:
        for k, v in list(
            out.items()
        ):  # capped reports (500 rows a page): read every page, so ties cannot pick the rows
            body = v[1] if isinstance(v, list) and len(v) > 1 and isinstance(v[1], dict) else {}
            if isinstance(body.get("rows"), list) and (body.get("count") or 0) > len(body["rows"]):
                key, q = k.split("?", 1)
                q = json.loads(q)
                rows = []
                for pg in range(1, body["count"] // 500 + 2):
                    r = await c.get(f"/api/reports/v3/{key}", headers=h, params=q | {"page_size": 500, "page": pg})
                    rows += r.json().get("rows") or []
                body["rows"] = rows
        for bid in sorted(ids):
            for p in (f"/api/bookings/{bid}", f"/api/bookings/{bid}/ledger"):
                r = await c.get(p, headers=h)
                out[p] = [r.status_code, r.json()]
        r = await c.get("/api/bookings", headers=h, params={"page_size": 100000})
        out["/api/bookings"] = [r.status_code, r.json()]
    json.dump(out, open(path, "w"), default=str)
    print(len(out), "requests dumped (reports + every booking page + ledger + list)")


def _norm(o, p5):
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k in NEW_KEYS or k in DROP:
                continue
            out[k] = _norm(v, p5)
        if isinstance(out.get("rows"), list):
            out["rows"] = sorted(out["rows"], key=lambda x: json.dumps(x, sort_keys=True, default=str))
        if isinstance(out.get("payments"), list):  # same-time receipts: the old code had no tie-breaker
            out["payments"] = sorted(out["payments"], key=lambda x: json.dumps(x, sort_keys=True, default=str))
        if isinstance(out.get("items"), list):
            out["items"] = sorted(out["items"], key=lambda x: json.dumps(x, sort_keys=True, default=str))
        return out
    if isinstance(o, list):
        return [
            _norm(x, p5)
            for x in o
            if not (isinstance(x, dict) and (x.get("key") in NEW_KEYS or x.get("key") == "three_totals"))
        ]
    return p5(o) if isinstance(o, str) else o


def diff(a: str, b: str):
    from services.p5_label import p5

    A = {k: _norm(v, p5) for k, v in json.load(open(a)).items()}
    B = {k: _norm(v, p5) for k, v in json.load(open(b)).items()}  # labels-only: stored "Cash" values also read as P5
    bad = [k for k in sorted(set(A) | set(B)) if A.get(k) != B.get(k)]
    import collections

    summary = collections.Counter()
    for k in bad:
        x, y = A.get(k), B.get(k)
        f = (
            sorted(set(x[1]) ^ set(y[1]) | {i for i in set(x[1]) & set(y[1]) if x[1][i] != y[1][i]})
            if x and y and isinstance(x[1], dict) and isinstance(y[1], dict)
            else ["?"]
        )
        summary[(k.split("?")[0], ",".join(f))] += 1
    for (rk, f), n in sorted(summary.items()):
        print(f"SUMMARY {rk} fields=[{f}] × {n}")
    print(
        "FIGURES (rows / totals / figures) differ in",
        sum(n for (rk, f), n in summary.items() if set(f.split(",")) - {"cols", "meta"}),
        "requests",
    )
    for k in bad[:25]:
        x, y = A.get(k), B.get(k)
        f = (
            sorted(set(x[1]) ^ set(y[1]) | {i for i in set(x[1]) & set(y[1]) if x[1][i] != y[1][i]})
            if (x and y and isinstance(x[1], dict) and isinstance(y[1], dict))
            else ["?"]
        )
        print("DIFF", k, f[:8])
    print(f"{len(A)} vs {len(B)} requests · {len(bad)} differences")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        asyncio.run(dump(sys.argv[2], sys.argv[3]))
    else:
        diff(sys.argv[2], sys.argv[3])
