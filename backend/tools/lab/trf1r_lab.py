"""TRF1R on a fresh copy (never the preview): python tools/lab/trf1r_lab.py dry|run|snap|cmp ...  (env: MONGO_URL of the lab mongod, LAB_DB the copy)
dry / run: services.flat_display.repair_flat_display on the copy (dry: counts + which bookings, nothing written);
snap OUT: every booking's flat_snapshot + flat_id + status; cmp A B: which bookings and fields differ between two snaps."""

import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def snap(out):
    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    rows = {
        b["id"]: b
        for b in db.bookings.find(
            {}, {"_id": 0, "id": 1, "flat_id": 1, "status": 1, "project_id": 1, "flat_snapshot": 1}
        )
    }
    Path(out).write_text(json.dumps(rows, default=str))
    print(len(rows))


def cmp(a, b):
    A, B = json.loads(Path(a).read_text()), json.loads(Path(b).read_text())
    ch = {}
    for i in sorted(set(A) | set(B)):
        x, y = A.get(i) or {}, B.get(i) or {}
        d = sorted({*x, *y} - {"flat_snapshot"})
        d = [k for k in d if x.get(k) != y.get(k)] + [
            f"flat_snapshot.{k}" for k in sorted({*(x.get("flat_snapshot") or {}), *(y.get("flat_snapshot") or {})})
            if (x.get("flat_snapshot") or {}).get(k) != (y.get("flat_snapshot") or {}).get(k)
        ]  # fmt: skip
        if d:
            ch[i] = {"fields": d, "project_id": x.get("project_id"), "status": x.get("status")}
    print(json.dumps({"bookings": len(A), "changed": len(ch), "by_field": _count(ch), "rows": ch}, indent=1))


def _count(ch):
    out = {}
    for v in ch.values():
        for f in v["fields"]:
            out[f] = out.get(f, 0) + 1
    return out


async def repair(dry):
    from db import db
    from services.flat_display import repair_flat_display

    got = await repair_flat_display(dry=dry)
    if dry:  # which ones (lab only): the same selection, read back
        from services.flat_display import FIELDS, shown

        rows = []
        async for f in db.flats.find({"booking_id": {"$nin": [None, ""]}}, {"_id": 0}):
            b = await db.bookings.find_one(
                {"id": f["booking_id"], "flat_id": f["id"]}, {"_id": 0, "flat_snapshot": 1, "project_name": 1, "id": 1}
            )
            s, w = (b or {}).get("flat_snapshot") or {}, shown(f)
            if b and any(k in s and s[k] != w[k] for k in FIELDS):
                rows.append(
                    {
                        "booking_id": b["id"],
                        "project": b.get("project_name"),
                        "shown": s.get("flat_number"),
                        "holds": f.get("flat_number"),
                    }
                )
        got["which"] = rows
    print(json.dumps(got, indent=1, default=str))


if __name__ == "__main__":
    from tools._env import bind_db

    if "127.0.0.1:27141" not in os.environ["MONGO_URL"] or not os.environ.get("LAB_DB", "").startswith("kkt_"):
        raise SystemExit("REFUSED: the lab copy only (MONGO_URL 127.0.0.1:27141, LAB_DB a copy)")
    bind_db(os.environ["LAB_DB"])
    part = sys.argv[1]
    if part in ("dry", "run"):
        asyncio.run(repair(part == "dry"))
    elif part == "snap":
        snap(sys.argv[2])
    else:
        cmp(sys.argv[2], sys.argv[3])
