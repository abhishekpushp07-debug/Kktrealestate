"""3SB: count the real Supabase objects per bucket and folder (prod/ must stay empty from preview). Read-only list calls.
Usage: python -m tools.supa_census"""

import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def _walk(supa, bucket, prefix):
    n = b = 0
    for it in await supa.list_prefix(bucket, prefix):
        name = prefix + it["name"]
        if it.get("id") is None:  # a folder
            dn, db_ = await _walk(supa, bucket, name + "/")
            n, b = n + dn, b + db_
        else:
            n, b = n + 1, b + int((it.get("metadata") or {}).get("size") or 0)
    return n, b


async def main():
    import supa

    assert supa.is_real(), "real keys not set"
    out = {}
    for bucket in ("kkt-media", "kkt-docs", "kkt-kyc"):
        for folder in (
            supa.env_name(),
        ):  # a preview process may not list prod/ (supa.own_folder); prod has its own project
            out[f"{bucket}/{folder}"] = dict(
                zip(("objects", "bytes"), await _walk(supa, bucket, folder + "/"), strict=True)
            )
    print(json.dumps(out))


asyncio.run(main())
