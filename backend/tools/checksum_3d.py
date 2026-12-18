"""3D Q-96 extended: the 3P checksum plus every non-test block's EFFECTIVE stage sequence (via the live resolver)."""

import asyncio
import hashlib
import json
import os
import runpy
import sys

sys.argv = sys.argv[:1] + ([] if len(sys.argv) < 2 else [])  # 3P part prints its own hashes only
base = runpy.run_path(os.path.join(os.path.dirname(__file__), "checksum_3p.py"))["out"]


async def _seqs():
    from db import db
    from routers.construction import stage_sequence_for_block

    out = {}
    async for b in db.blocks.find({}, {"_id": 0}):
        if "tscheck" in json.dumps(b, default=str):
            continue
        seq = await stage_sequence_for_block(b)
        out[b["id"]] = [(s["stage_id"], s["seq"]) for s in seq]
    return out


seqs = asyncio.run(_seqs())
m = hashlib.sha256(json.dumps(seqs, sort_keys=True).encode()).hexdigest()[:16]
out = {**base, "block_effective_stage_sequences": [m, len(seqs)]}
print(json.dumps(out))
