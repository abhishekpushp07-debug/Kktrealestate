# CM server tracer (untracked). Loaded by Python at start-up via PYTHONPATH=/root/cm; active only in the private
# test backend (uvicorn + CM_OUT set). Wraps read-model / cache functions in memory to log their timing.
import functools
import importlib.abc
import importlib.machinery
import json
import os
import sys
import time

_ON = bool(os.environ.get("CM_OUT")) and any("uvicorn" in a for a in sys.orig_argv)
if _ON:
    _fh = open(os.path.join(os.environ["CM_OUT"], "server_trace.jsonl"), "a")

    def log(ev, **kw):
        ac = sys.modules.get("services.after_commit")
        if ac is not None:
            kw["acq"] = [len(ac._TASKS), dict(ac._QUEUED)]
        csm = sys.modules.get("core.company_scope")
        if csm is not None:
            kw["co"] = (csm.COMPANY.get() or "-")[:8]
            kw["wh"] = (csm.WHERE.get() or "-")[:40]
        kw.update(ev=ev, w=round(time.time(), 4))
        _fh.write(json.dumps(kw, default=str) + "\n")
        _fh.flush()

    def wrap_async(mod, name, before=None, after=None):
        f = getattr(mod, name)

        @functools.wraps(f)
        async def w(*a, **k):
            t = time.time()
            if before:
                before(t, a, k)
            r = await f(*a, **k)
            if after:
                after(t, a, k, r)
            return r

        setattr(mod, name, w)

    def p_state(m):
        wrap_async(m, "persist", before=lambda t, a, k: log("persist", **{x: y for x, y in k.items() if y}))
        wrap_async(m, "clear", before=lambda t, a, k: log("clear", flushed={x: list(y) if isinstance(y, set) else y for x, y in a[0].items()}, started=a[1]))
        wrap_async(m, "shared_pending", after=lambda t, a, k, r: log("shared_pending", r=r, local=m.pending()))
        wrap_async(m, "lease", after=lambda t, a, k, r: log("lease", want=sorted(a[0]) if not isinstance(a[0], list) else a[0], got=sorted(r)))

    def p_rm(m):
        f = m.mark_dirty

        def mark_dirty(*a, **k):
            task = m._dirty["task"]
            log("mark_dirty", a=a, k=k, task_running=bool(task and not task.done()))
            return f(*a, **k)

        m.mark_dirty = mark_dirty
        wrap_async(m, "_flush", before=lambda t, a, k: log("flush_start", dirty={x: (sorted(y) if isinstance(y, set) else y) for x, y in m._dirty.items() if x != "task"}),
                   after=lambda t, a, k, r: log("flush_end", ms=round((time.time() - t) * 1000)))
        wrap_async(m, "refresh_project", after=lambda t, a, k, r: log("refresh_project", pid=a[0] if a else k, bookings=(r or {}).get("bookings"), ms=round((time.time() - t) * 1000)))
        wrap_async(m, "compute_dashboard", after=lambda t, a, k, r: log("compute_dashboard", bookings=r["payload"]["totals"]["bookings"], ms=round((time.time() - t) * 1000)))
        wrap_async(m, "get_dashboard", after=lambda t, a, k, r: log("get_dashboard", bookings=r["payload"]["totals"]["bookings"], computed_at=r.get("computed_at"), ms=round((time.time() - t) * 1000)))

    def p_ttl(m):
        inv = m.invalidate

        def invalidate(prefix):
            if prefix.startswith(("home:", "dash:")):
                log("invalidate", p=prefix, gen=m._gen[0] + 1)
            return inv(prefix)

        m.invalidate = invalidate
        c = m.cached

        @functools.wraps(c)
        async def cached(key, ttl, compute, *a, **k):
            if not key.startswith("home:"):
                return await c(key, ttl, compute, *a, **k)
            t, h0 = time.time(), m.HITS["hit"]
            r = await c(key, ttl, compute, *a, **k)
            log("home_cached", hit=m.HITS["hit"] > h0, gen=m._gen[0], bookings=r.get("totals", {}).get("bookings") if isinstance(r, dict) else None, ms=round((time.time() - t) * 1000))
            return r

        m.cached = cached

    PATCHES = {"services.read_model_state": p_state, "services.read_models": p_rm, "services.ttlcache": p_ttl}

    class _Hook(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            if name not in PATCHES:
                return None
            spec = importlib.machinery.PathFinder.find_spec(name, path)
            if spec is None:
                return None
            orig = spec.loader.exec_module

            def exec_module(module, orig=orig, name=name):
                orig(module)
                PATCHES[name](module)
                log("patched", mod=name)

            spec.loader.exec_module = exec_module
            return spec

    sys.meta_path.insert(0, _Hook())
