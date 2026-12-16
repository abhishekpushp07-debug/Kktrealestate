"""5S S4: which caches a write retires. A payment must leave Masters, inventory reports and the static Home parts in
place, and still move every money stamp. Runs in its own interpreter (its own event loop and Motor client) against
the test DB: python -m tools.stamp_probe <db_name> <company_id>. Prints one JSON line."""

import asyncio
import json
import os
import sys


async def main(cid: str):
    from routers import catalogues, home_bundle, reports_v3
    from services import stamps, ttlcache

    inv_spec = {"key": "inventory-status"}
    money_spec = {"key": "customer-status"}

    async def snap():
        return {
            "masters": await catalogues.catalogue_stamp(cid),
            "inventory": await reports_v3._data_stamp_read(reports_v3._deps(inv_spec), cid),
            "home_static": await stamps.read(cid, home_bundle.STATIC_DEPS),
            "money_report": await reports_v3._data_stamp_read(reports_v3._deps(money_spec), cid),
            "shared": await ttlcache._data_stamp_read(),
        }

    out = {}
    for action in ("payment.create", "demand.raise", "waiver.approve", "ledger.rebuild", "refund.create"):
        a = await snap()
        await stamps.bump(cid, action)
        b = await snap()
        out[action] = sorted(k for k in a if a[k] != b[k])
    print(json.dumps(out))


if __name__ == "__main__":
    os.environ["DB_NAME"] = sys.argv[1]
    asyncio.run(main(sys.argv[2]))
