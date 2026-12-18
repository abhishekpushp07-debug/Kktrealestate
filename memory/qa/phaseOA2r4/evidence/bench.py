"""OA2-r4 lab micro-benchmark (not committed): website request cost through main's vs oa2r4's LoadShedMiddleware, no owner traffic."""
import asyncio, importlib.util, statistics, sys, time
import httpx
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.responses import JSONResponse
from starlette.routing import Route
sys.path.insert(0, "/root/oa2r4wt/backend")

def load(name):
    spec = importlib.util.spec_from_file_location(name, f"/root/oa2r4/bench/{name}.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

async def home(request):
    return JSONResponse({"ok": True})

async def run(mod, n=4000):
    app = Starlette(routes=[Route("/api/dashboard/home", home)], middleware=[Middleware(mod.LoadShedMiddleware)])
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://lab") as c:
        for _ in range(200): await c.get("/api/dashboard/home")
        ts = []
        for _ in range(n):
            t = time.perf_counter(); await c.get("/api/dashboard/home"); ts.append(time.perf_counter() - t)
    ts.sort(); return ts[len(ts) // 2] * 1e6, ts[int(0.95 * len(ts))] * 1e6

mods = {"main": load("ls_main"), "r4": load("ls_r4")}
res = {"main": [], "r4": []}
for i in range(6):
    for k in (("main", "r4") if i % 2 == 0 else ("r4", "main")):
        res[k].append(asyncio.run(run(mods[k])))
for k, v in res.items():
    print(k, "p50 us", round(statistics.median(x[0] for x in v), 1), "p95 us", round(statistics.median(x[1] for x in v), 1))
m50, r50 = (statistics.median(x[0] for x in res[k]) for k in ("main", "r4")); m95, r95 = (statistics.median(x[1] for x in res[k]) for k in ("main", "r4"))
print(f"r4 vs main: p50 {100*(r50/m50-1):+.1f} %, p95 {100*(r95/m95-1):+.1f} % (per request, in-process, median of 6 interleaved runs x 4000)")
