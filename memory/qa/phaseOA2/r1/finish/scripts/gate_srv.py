"""oa2r1f lab-only server: the oa2 app + GET /api/_lab/gates (gate counters and semaphore values). Never deployed."""

import asyncio

from routers import owner_app as OA
from server import app


@app.get("/api/_lab/gates")
async def _lab_gates():
    loop = asyncio.get_running_loop()
    sem = {n: (OA._SEM[(id(c), loop)]._value if (id(c), loop) in OA._SEM else c["max"]) for n, c in (("turn", OA.TURN), ("cold", OA.COLD))}
    return {"turn": dict(OA.TURNS), "cold": dict(OA.BUILDS), "sem": sem, "max": {"turn": OA.TURN["max"], "cold": OA.COLD["max"]}}
