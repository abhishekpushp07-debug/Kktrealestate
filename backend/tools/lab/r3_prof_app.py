"""R3 profiling wrapper (lab only, never shipped): `uvicorn r3_prof_app:app` from a backend dir. Same app, plus per-
request wall / Mongo command count + time (pymongo listener), event-loop lag, GC pauses, RSS, process CPU. Dumps to
$R3_OUT every 5 s."""

import asyncio
import contextvars
import gc
import json
import os
import resource
import threading
import time

from pymongo import monitoring

CUR = contextvars.ContextVar("r3cur", default=None)
LOCK = threading.Lock()
ORPHAN = [0, 0.0]


class _L(monitoring.CommandListener):
    def started(self, event):
        pass

    def succeeded(self, event):
        self._add(event)

    def failed(self, event):
        self._add(event)

    def _add(self, e):
        st = CUR.get()
        with LOCK:
            tgt = st if st is not None else ORPHAN
            tgt[0] += 1
            tgt[1] += e.duration_micros / 1000


monitoring.register(_L())

from server import app  # noqa: E402

GC = {"ms": 0.0, "n0": 0, "n1": 0, "n2": 0, "max_ms": 0.0}
_T = [0.0]


def _gc(phase, info):
    if phase == "start":
        _T[0] = time.perf_counter()
    else:
        d = (time.perf_counter() - _T[0]) * 1000
        GC["ms"] += d
        GC["max_ms"] = max(GC["max_ms"], d)
        GC[f"n{info['generation']}"] += 1


gc.callbacks.append(_gc)
LAG: list = []
_BG: list = []
REQ: list = []


async def _loop():
    out, last = os.environ.get("R3_OUT"), time.time()
    while True:
        t = time.perf_counter()
        await asyncio.sleep(0.05)
        LAG.append(round((time.perf_counter() - t - 0.05) * 1000, 2))
        if out and time.time() - last > 5:
            last = time.time()
            ru = resource.getrusage(resource.RUSAGE_SELF)
            snap = {"req": REQ, "lag": LAG, "gc": GC, "orphan": ORPHAN, "cpu_s": ru.ru_utime + ru.ru_stime,
                    "rss_mb": ru.ru_maxrss / 1024, "t": time.time()}  # fmt: skip
            with open(out + ".tmp", "w") as fh:
                json.dump(snap, fh)
            os.replace(out + ".tmp", out)


@app.middleware("http")
async def _prof(request, call_next):
    if not _BG:
        _BG.append(asyncio.get_running_loop().create_task(_loop()))
    st = [0, 0.0]
    tok = CUR.set(st)
    t = time.perf_counter()
    c = time.thread_time()
    try:
        return await call_next(request)
    finally:
        CUR.reset(tok)
        p = request.url.path
        if p.startswith("/api/"):
            REQ.append([p + ("?compact" if "view=compact" in str(request.url.query) else ""),
                        round((time.perf_counter() - t) * 1000, 1), st[0], round(st[1], 1),
                        round((time.thread_time() - c) * 1000, 1), round(time.time(), 2)])  # fmt: skip


