"""5S S0 Speed monitor: browser timing beacons (no PII) → in-memory ring + capped collection (w=1, off the request path);
System Health → Speed summary (Super Admin) with p50/p95, slowest calls, budgets and the production runtime card."""

import asyncio
import logging
import os
import re
import socket
import time
from collections import deque
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from pymongo import WriteConcern

from db import db
from deps import get_current_user
from utils import ApiError

router = APIRouter(prefix="/speed", tags=["speed"])
RING: deque = deque(maxlen=5000)
COLL = "speed_samples"
CAP_BYTES = 20 * 1024 * 1024
BOOT = {"at": datetime.now(UTC).isoformat(), "mono": time.monotonic(), "serving_after_s": None}
BUDGET = {"screen_ms": 1500, "server_ms": 150, "screen_kb": 150, "screen_calls": 3, "cold_s": 3}
_ID = re.compile(r"/(?:[0-9a-f]{8}-[0-9a-f-]{27}|[0-9a-f]{24}|\d+)(?=/|$)", re.IGNORECASE)
_ready = [False]


class Sample(BaseModel):
    k: str = Field(pattern="^(screen|call)$")
    s: str = Field("", max_length=80)  # screen route pattern
    p: str = Field("", max_length=120)  # API path (ids stripped again here)
    m: str = Field("GET", max_length=7)
    st: int = 0
    ms: float = Field(0, ge=0, le=600000)
    sv: float | None = None  # server total (Server-Timing)
    db: float | None = None
    q: int | None = None
    kb: float | None = None
    n: int | None = None  # calls in the screen window
    cold: bool = False
    dev: str = Field("", max_length=8)
    net: str = Field("", max_length=8)


class Beacon(BaseModel):
    samples: list[Sample] = Field(max_length=200)


def _clean(s: Sample) -> dict:
    d = s.model_dump()
    d["p"] = _ID.sub("/:id", d["p"].split("?")[0])
    d["s"] = _ID.sub("/:id", d["s"].split("?")[0])
    return d


async def _coll():
    if not _ready[0]:
        if COLL not in await db.list_collection_names():
            try:
                await db.create_collection(COLL, capped=True, size=CAP_BYTES)
            except Exception:
                logging.getLogger(__name__).debug("speed_samples exists", exc_info=True)
        _ready[0] = True
    return db.get_collection(COLL, write_concern=WriteConcern(w=1))


async def _store(rows: list[dict]):
    try:
        await (await _coll()).insert_many(rows, ordered=False)
    except Exception:
        logging.getLogger(__name__).debug("speed sample write failed", exc_info=True)


_tasks: set = set()


def _bg(coro):
    t = asyncio.create_task(coro)
    _tasks.add(t)
    t.add_done_callback(_tasks.discard)


@router.post("/beacon")
async def beacon(body: Beacon, user: dict = Depends(get_current_user)):
    if os.environ.get("KKT_SPEED_MONITOR", "on") == "off":  # switch: the browser stops sending on this answer
        return {"ok": True, "off": True}
    at = datetime.now(UTC)
    rows = [{**_clean(s), "at": at, "pid": os.getpid()} for s in body.samples]
    RING.extend(rows)
    if rows:
        _bg(_store([dict(r) for r in rows]))
    return {"ok": True, "n": len(rows)}


def runtime() -> dict:
    def cmd(pid):
        try:
            return open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode()[:300].strip()
        except OSError:
            return None

    me, parent = cmd(os.getpid()), cmd(os.getppid())
    m = re.search(r"--workers[ =](\d+)", f"{me} {parent}")
    region = {k: v for k, v in os.environ.items() if re.search(r"REGION|ZONE|LOCATION|DATACENTER", k) and len(v) < 60}
    env = __import__("supa").env_name()
    return {
        "pid": os.getpid(),
        "workers": int(m.group(1)) if m else int(os.environ.get("WEB_CONCURRENCY") or "1"),
        "reload": "--reload" in f"{me} {parent}",
        "command": me,
        "parent_command": parent,
        "env": env,
        "host": socket.gethostname(),
        "region": region or None,
        "cpus": os.cpu_count(),
        "started_at": BOOT["at"],
        "uptime_s": round(time.monotonic() - BOOT["mono"]),
        "serving_after_s": BOOT["serving_after_s"],
    }


async def record_boot(serving_after_s: float):
    BOOT["serving_after_s"] = round(serving_after_s, 2)
    rt = runtime()
    __import__("logging").getLogger(__name__).warning(
        "[runtime] pid=%s workers=%s reload=%s env=%s host=%s serving_after=%.2fs cmd=%s",
        rt["pid"], rt["workers"], rt["reload"], rt["env"], rt["host"], serving_after_s, rt["command"],
    )  # fmt: skip
    await _store([{"k": "boot", "at": datetime.now(UTC), "pid": rt["pid"], "ms": serving_after_s * 1000,
                   "host": rt["host"]}])  # fmt: skip


def _pct(v: list[float], p: float):
    if not v:
        return None
    v = sorted(v)
    return round(v[min(len(v) - 1, round(p * (len(v) - 1)))], 1)


def _group(rows, key):
    out = {}
    for r in rows:
        out.setdefault(key(r), []).append(r)
    return out


def _summ(rows: list[dict]) -> dict:
    screens = [r for r in rows if r["k"] == "screen"]
    calls = [r for r in rows if r["k"] == "call"]
    per_screen = []
    for (s, dev), g in sorted(_group(screens, lambda r: (r["s"], r.get("dev") or "?")).items()):
        ms = [r["ms"] for r in g]
        kb = [r["kb"] for r in g if r.get("kb") is not None]
        n = [r["n"] for r in g if r.get("n") is not None]
        per_screen.append({"screen": s, "device": dev, "count": len(g), "p50_ms": _pct(ms, 0.5), "p95_ms": _pct(ms, 0.95),
                           "p95_kb": _pct(kb, 0.95), "p95_calls": _pct(n, 0.95),
                           "nets": sorted({r.get("net") or "?" for r in g}),
                           "over_budget": (_pct(ms, 0.95) or 0) > BUDGET["screen_ms"]})  # fmt: skip
    per_call = []
    for (m, p), g in sorted(_group(calls, lambda r: (r["m"], r["p"])).items()):
        ms = [r["ms"] for r in g]
        sv = [r["sv"] for r in g if r.get("sv") is not None]
        per_call.append({"method": m, "path": p, "count": len(g), "p50_ms": _pct(ms, 0.5), "p95_ms": _pct(ms, 0.95),
                         "p95_server_ms": _pct(sv, 0.95), "p95_db_ms": _pct([r["db"] for r in g if r.get("db") is not None], 0.95),
                         "p95_queries": _pct([r["q"] for r in g if r.get("q") is not None], 0.95),
                         "p95_kb": _pct([r["kb"] for r in g if r.get("kb") is not None], 0.95),
                         "over_budget": (_pct(sv, 0.95) or 0) > BUDGET["server_ms"]})  # fmt: skip
    per_call.sort(key=lambda r: -(r["p95_ms"] or 0))
    slow = sorted(calls, key=lambda r: -r["ms"])[:20]
    return {
        "samples": len(rows),
        "cold_starts": sum(1 for r in rows if r.get("cold")),
        "screens": per_screen,
        "calls": per_call[:60],
        "slowest": [{k: r.get(k) for k in ("m", "p", "s", "ms", "sv", "db", "q", "kb", "st", "dev", "net", "cold")}
                    | {"at": r["at"].isoformat() if hasattr(r["at"], "isoformat") else r["at"]} for r in slow],
    }  # fmt: skip


@router.get("/summary")
async def summary(user: dict = Depends(get_current_user)):
    if "Super Admin" not in (user.get("role_names") or []):
        raise ApiError(403, "Only the Owner / Super Admin can open the Speed monitor", "PERMISSION_DENIED")
    now = datetime.now(UTC)
    since = now - timedelta(hours=24)
    try:
        rows = await db[COLL].find({"at": {"$gte": since}}, {"_id": 0}).to_list(200000)
    except Exception:  # noqa: BLE001
        rows = [r for r in RING if r["at"] >= since]
    boots = [r for r in rows if r["k"] == "boot"]
    rows = [r for r in rows if r["k"] != "boot"]
    t0 = time.perf_counter()
    await db.command("ping")
    ping = round((time.perf_counter() - t0) * 1000, 1)
    hour = [r for r in rows if r["at"].replace(tzinfo=UTC) >= now - timedelta(hours=1)]
    return {
        "budget": BUDGET,
        "h1": _summ(hour),
        "h24": _summ(rows),
        "runtime": {
            **runtime(),
            "db_ping_ms": ping,
            "boots_24h": len(boots),
            "boot_serving_after_s": [round(b["ms"] / 1000, 2) for b in boots[-10:]],
        },
    }
