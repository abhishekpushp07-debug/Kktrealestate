"""One-off (not committed): audited removal of iteration_32 tscheck-rc*-dot photos + bogus preview served_hosts."""

import asyncio
import json
import sys

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")

import storage  # noqa: E402
import supa  # noqa: E402
from db import db  # noqa: E402
from services import media  # noqa: E402
from utils import write_audit  # noqa: E402

BOGUS = [
    "www.billpe.com",
    "billpe.com",
    "www.billpe.com.evil.io",
    "x.preview.emergentagent.com",
]
DRY = "--apply" not in sys.argv


async def main():
    files = await db.files.find(
        {
            "kind": "construction_photo",
            "filename": {"$regex": r"^tscheck-rc[0-9]*-dot"},
        },
        {"_id": 0},
    ).to_list(None)
    ids = [f["id"] for f in files]
    keys = {f["storage_key"] for f in files}
    actor = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    out = {
        "dry_run": DRY,
        "files": [(f["id"], f["filename"], f.get("entity_id")) for f in files],
    }
    out["uploads_media"] = await db.media_uploads.count_documents(
        {"file_id": {"$in": ids}}
    )
    out["uploads_legacy"] = await db.uploads.count_documents(
        {"filename": {"$regex": r"^tscheck-rc[0-9]*-dot"}}
    )
    hosts = [
        h["host"]
        for h in await db.served_hosts.find({}, {"_id": 0, "host": 1}).to_list(None)
    ]
    out["served_hosts_before"] = hosts
    if DRY:
        print(json.dumps(out, indent=1))
        return
    await db.files.delete_many({"id": {"$in": ids}})
    await db.media_uploads.delete_many({"file_id": {"$in": ids}})
    await db.uploads.delete_many({"filename": {"$regex": r"^tscheck-rc[0-9]*-dot"}})
    objects = []
    for k in keys:
        if k.startswith(supa.PREFIX):
            shared = await media.in_use(k)
        else:
            shared = bool(await db.files.find_one({"storage_key": k}, {"_id": 1}))
        if not shared:
            await storage.delete_object(k)
        objects.append(
            {"key": k[-24:], "deleted": not shared, "kept_other_referrer": shared}
        )
    out["objects"] = objects
    await write_audit(
        actor,
        "admin.test_data_purged",
        "file",
        "tscheck-rc-dot",
        before={"files": out["files"], "objects": objects},
        after={"reason": "tester residue (iteration_32)"},
    )
    r = await db.served_hosts.delete_many({"host": {"$in": BOGUS}})
    await write_audit(
        actor,
        "admin.served_hosts_cleaned",
        "served_hosts",
        "preview",
        before={"hosts": hosts},
        after={
            "removed": BOGUS,
            "reason": "written by unauthenticated tester requests (pre-96d4853)",
        },
    )
    out["served_hosts_removed"] = r.deleted_count
    out["served_hosts_after"] = [
        h["host"]
        for h in await db.served_hosts.find({}, {"_id": 0, "host": 1}).to_list(None)
    ]
    print(json.dumps(out, indent=1))


asyncio.run(main())
