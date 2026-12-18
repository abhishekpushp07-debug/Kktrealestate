"""5S S7 (REQ-688): database size per collection for System Health, warning above 70 % of the plan's budget
(DB_SIZE_BUDGET_MB). Cached for 10 minutes: collStats on every collection is not free."""

import os
import time

from db import db

_CACHE: dict = {"at": 0.0, "value": None}


async def status() -> dict:
    if _CACHE["value"] and time.time() - _CACHE["at"] < 600:
        return _CACHE["value"]
    budget_mb = float(os.environ.get("DB_SIZE_BUDGET_MB") or 512)
    rows = []
    for name in await db.list_collection_names():
        try:
            s = await db.command("collStats", name)
        except Exception:  # noqa: BLE001
            continue
        rows.append({"name": name, "mb": round((s.get("storageSize", 0) + s.get("totalIndexSize", 0)) / 1e6, 2),
                     "count": s.get("count", 0)})  # fmt: skip
    rows.sort(key=lambda r: -r["mb"])
    total = round(sum(r["mb"] for r in rows), 1)
    pct = round(100 * total / budget_mb, 1) if budget_mb else 0
    val = {"total_mb": total, "budget_mb": budget_mb, "pct": pct, "warn": pct > 70, "top": rows[:12]}
    _CACHE.update(at=time.time(), value=val)
    return val
