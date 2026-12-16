"""One-off (not committed), part 2 of the iteration_32 cleanup. The records (5 files, 4 media_uploads, 1 upload) were
removed in part 1. This part deletes stored objects that have no other referrer (H1), then writes the audits and removes
the bogus preview served_hosts."""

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

P = "sb:kkt-media/preview/182de9cf-682c-4b2b-9ded-57c88e7d418f/photo/2026/11/"
FILES = {
    "4a3d2d2d-9bf0-449f-a794-bce3b55c12d7": (
        "tscheck-rc-dot-1795403878891.png",
        "photos/d0/d0ca6efe451b4f22b3514809275a5090.png",
    ),
    "9b373f0f-ad57-4a80-b16c-24c83d42d1d9": (
        "tscheck-rc-dot-1795403902073.png",
        P + "c414cd0e204de974f73753c7e28d7638e7b3691bb8b1a2bab6b25bb7fed7ce77.png",
    ),
    "b02fad92-6c18-4266-9010-7b751e954ae1": (
        "tscheck-rc2-dot-1795403921422.png",
        P + "fcf6f60ede6007422f77206d961ede100c2bf58fa94a2fe4ffab32e16ee680d6.png",
    ),
    "c62f00e6-aa9a-4280-a81a-63cf3765bc78": (
        "tscheck-rc2-dot-1795404008618.png",
        P + "91974e825bc67b255f86ec86c428476e1159fb46f9ede0cc9c7d5e32cb4ce137.png",
    ),
    "7b80e282-d306-4791-994b-2d71930505a8": (
        "tscheck-rc2-dot-1795404027385.png",
        P + "575f9b9d7ab31b4410a05db770e6940581eba4ca4e25fdc401d0bf2f02b3f580.png",
    ),
}
BOGUS = [
    "www.billpe.com",
    "billpe.com",
    "www.billpe.com.evil.io",
    "x.preview.emergentagent.com",
]


async def main():
    assert supa.env_name() == "preview", supa.env_name()
    supa.note_host(
        supa.expected_host(), "/api/admin"
    )  # this one-off admin process acts on the preview site only
    assert not await db.files.find_one({"id": {"$in": list(FILES)}}), (
        "records still present"
    )
    objects = []
    for fid, (name, k) in FILES.items():
        shared = (
            await media.in_use(k)
            if k.startswith(supa.PREFIX)
            else bool(await db.files.find_one({"storage_key": k}))
        )
        if not shared:
            await storage.delete_object(k)
        objects.append(
            {
                "file": fid,
                "name": name,
                "key_tail": k[-20:],
                "object_deleted": not shared,
                "kept_other_referrer": shared,
            }
        )
    actor = await db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    await write_audit(
        actor,
        "admin.test_data_purged",
        "file",
        "tscheck-rc-dot",
        before={"objects": objects},
        after={
            "reason": "tester residue (iteration_32): files + media_uploads + uploads removed"
        },
    )
    hosts = [
        h["host"]
        for h in await db.served_hosts.find({}, {"_id": 0, "host": 1}).to_list(None)
    ]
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
    after = [
        h["host"]
        for h in await db.served_hosts.find({}, {"_id": 0, "host": 1}).to_list(None)
    ]
    print(
        json.dumps(
            {
                "objects": objects,
                "served_hosts_removed": r.deleted_count,
                "served_hosts_after": after,
            },
            indent=1,
        )
    )


asyncio.run(main())
