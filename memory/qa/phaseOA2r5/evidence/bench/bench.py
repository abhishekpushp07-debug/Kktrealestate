"""OA2-r5 lab micro-benchmark (not committed): cost per request through main's (r4) vs r5's LoadShedMiddleware, for the
real phone's owner-app call (r5: its key is a linked hash) and a website call, no other traffic."""
import asyncio, hashlib, importlib.util, statistics, sys, time
import httpx
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.responses import JSONResponse
from starlette.routing import Route
sys.path.insert(0, "/root/oa2r5wt/backend")
KEY = "k" * 43

def load(name):
    spec = importlib.util.spec_from_file_location(name, f"/root/oa2r5/bench/{name}.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

async def ok(request):
    return JSONResponse({"ok": True})

async def run(mod, path, n=4000):
    if hasattr(mod, "set_linked"): mod.set_linked({hashlib.sha256(KEY.encode()).hexdigest()})
    app = Starlette(routes=[Route(path, ok)], middleware=[Middleware(mod.LoadShedMiddleware)])
    h = {"Authorization": "Bearer " + KEY}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://lab") as c:
        for _ in range(200): await c.get(path, headers=h)
        ts = []
        for _ in range(n):
            t = time.perf_counter(); await c.get(path, headers=h); ts.append(time.perf_counter() - t)
    ts.sort(); return ts[len(ts) // 2] * 1e6, ts[int(0.95 * len(ts))] * 1e6

mods = {"main": load("ls_main"), "r5": load("ls_r5")}
for path in ("/api/owner-app/v1/reports/fin-1", "/api/dashboard/home"):
    res = {"main": [], "r5": []}
    for i in range(6):
        for k in (("main", "r5") if i % 2 == 0 else ("r5", "main")):
            res[k].append(asyncio.run(run(mods[k], path)))
    m50, r50 = (statistics.median(x[0] for x in res[k]) for k in ("main", "r5")); m95, r95 = (statistics.median(x[1] for x in res[k]) for k in ("main", "r5"))
    print(f"{path}: main p50 {m50:.1f} us p95 {m95:.1f} us; r5 p50 {r50:.1f} us p95 {r95:.1f} us; r5 vs main p50 {100*(r50/m50-1):+.1f} %, p95 {100*(r95/m95-1):+.1f} % (median of 6 interleaved x 4000)")
