"""PPH1 (read-only): every project photo / cover key on this database, and what object storage answers for it."""

import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


async def main():
    from db import db
    from storage import get_object

    out = []
    async for p in db.projects.find(
        {}, {"_id": 0, "id": 1, "name": 1, "photos": 1, "cover_storage_key": 1, "cover_display_key": 1}
    ):
        keys = [("cover", p.get("cover_storage_key"))] if p.get("cover_storage_key") else []
        keys += [(x.get("id"), x.get("display_key") or x.get("storage_key")) for x in p.get("photos") or []]
        for pid, k in keys:
            try:
                data, ctype = await get_object(k)
                got = {"ok": True, "bytes": len(data), "type": ctype}
            except Exception as e:  # noqa: BLE001 — the answer is what we report
                got = {"ok": False, "error": type(e).__name__, "status": getattr(e, "status_code", None),
                       "code": getattr(e, "code", None), "msg": str(e)[:160]}  # fmt: skip
            out.append({"project": p["name"], "photo": pid, "key": k} | got)
    print(json.dumps({"db": os.environ["DB_NAME"], "photos": out}, indent=1))


asyncio.run(main())
