"""S9 load lab (REQ-689/690, JRN-373). Scratch DB restored from an archive, own backend (no --reload, N workers),
virtual staff users ramped 1 → 10 → 25 → 50 with a realistic mix, 3 throttled phone browsers at the 25-user step.
Never touches test_database: its counts and Q-96 are checked before/after, and the scratch DB is dropped at the end.
  python tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume --workers 1 \
      --out /app/memory/qa/phase5s/lab/vol_w1.md"""

import argparse
import asyncio
import json
import os
import random
import subprocess
import sys
import time
from collections import defaultdict
from datetime import date

import httpx
import psutil
from pymongo import MongoClient

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
from _env import DEMO_PASSWORD  # noqa: E402

R = random.Random(7)
S2 = False  # --s2
HOME_EXTRAS = "on"  # --home-extras on|off (5S S2 A/B): off = Home fetches loan reminders + pinned views itself
S2_SCREENS = {
    "home": lambda b: [("home/bundle", "GET", "/api/home/bundle?period=month"),
                       ("agreement-desk/counts", "GET", "/api/bookings/agreement-desk/list?counts_only=true"),
                       ("notifications/unread", "GET", "/api/notifications/unread-count"),
                       ("universal/views", "GET", "/api/universal/views")],
    "bookings": lambda b: [("bookings list", "GET", "/api/bookings?page=1&page_size=24&sort=-booking_date&view=compact"),
                           ("projects", "GET", "/api/projects?page_size=100&with_total=false")],
    "booking": lambda b: [("booking/bundle", "GET", f"/api/bookings/{b}/bundle")],
}  # fmt: skip
WRITES = 15  # % of actions that write (REQ-690); --writes overrides
CUS = False  # A2 --cus: CUS-1…5 join FIN-1…5 in the Powerful share (Q-128 + Q-135 in one lab)
FIN = 20  # A1-d: weight of Powerful Financials inside the report share; --fin 0 = the before run
FOCUS = False  # R4 --focus: only the flagged screens
DB = "kkt_lab_run"
PORT, PROXY = 8093, 8094
BYPASS = os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")
MC = MongoClient(os.environ["MONGO_URL"])
BUDGET = {"screen_ms": 1500, "server_ms": 150, "screen_kb": 150, "screen_calls": 3}


def q96():
    out = subprocess.run([sys.executable, os.path.join(TOOLS, "checksum_3p.py"), "--stable"], capture_output=True, text=True,
                         env={**os.environ, "DB_NAME": "test_database"}, cwd=BACKEND)  # fmt: skip
    d = MC["test_database"]
    biz = (
        "projects",
        "blocks",
        "flats",
        "customers",
        "bookings",
        "payments",
        "demands",
        "ledger_entries",
        "leads",
        "users",
    )
    return out.stdout.strip().splitlines()[0], {
        c: d[c].count_documents({}) for c in biz
    }  # business data, not live logs


def quiesce(timeout_s: float = 180) -> bool:
    """True once the lab DB has had no pending read-model mark for 3 s in a row (every flush has landed)."""
    t_end, calm = time.time() + timeout_s, 0
    while time.time() < t_end:
        calm = calm + 1 if MC[DB].read_model_marks.count_documents({"_id": {"$ne": "__v"}}) == 0 else 0
        if calm >= 3:
            return True
        time.sleep(1)
    return False


def start(workers, backend=BACKEND, port=PORT, redis=None):
    env = {**os.environ, "DB_NAME": DB, "ERP_PUBLIC_URL": "http://localhost", "LOGIN_RATE_LIMIT_BYPASS_TOKEN": BYPASS,
           "KKT_STORAGE_GUARD": "1", "BACKUP_ENABLED": "0", "DEMO_AUTO_REFRESH": "false",
           "KKT_HOME_EXTRAS": HOME_EXTRAS, **({"REDIS_URL": redis} if redis else {})}  # fmt: skip
    log = open(f"/tmp/lab_backend_{workers}.log", "w")  # noqa: SIM115
    if os.environ.get("KKT_LAB_APP"):  # R3: a profiling wrapper module (lab only)
        env["PYTHONPATH"] = os.environ.get("KKT_LAB_PATH", "")
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", os.environ.get("KKT_LAB_APP", "server:app"), "--host", "127.0.0.1", "--port", str(port),
                          "--workers", str(workers), "--no-access-log"], cwd=backend, env=env, stdout=log,
                         stderr=subprocess.STDOUT, start_new_session=True)  # fmt: skip
    for _ in range(600):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=2).json()["startup"]["done"]:
                return p
        except (httpx.HTTPError, ValueError, KeyError):
            pass
        time.sleep(1)
    raise SystemExit("lab backend did not start")


def tree(p):
    try:
        ps = [psutil.Process(p.pid), *psutil.Process(p.pid).children(recursive=True)]
    except psutil.Error:
        return []
    return ps


class Lab:
    def __init__(s, c, h, ctx):
        s.c, s.h, s.x = c, h, ctx
        s.ep, s.scr, s.dbq, s.sv, s.errs = (
            defaultdict(list),
            defaultdict(list),
            defaultdict(list),
            defaultdict(list),
            defaultdict(int),
        )

    async def call(s, name, m, path, body=None, key=None):
        hh = s.h | ({"Idempotency-Key": key or os.urandom(8).hex()} if m != "GET" else {})
        t = time.perf_counter()
        try:
            r = await R.choice(s.c).request(m, path, json=body, headers=hh)  # load balancer: any copy
            ms = (time.perf_counter() - t) * 1000
            if r.status_code >= 500 or r.status_code in (400, 401, 403, 422, 429):
                s.errs[f"{name} {r.status_code}"] += 1
            st = r.headers.get("server-timing", "")
            for part in st.split(","):
                k, _, v = part.strip().partition(";dur=")
                if k == "total" and v:
                    s.sv[name].append(float(v.split(";")[0]))
                if k == "dbq" and v:
                    s.dbq[name].append(float(v.split(";")[0]))
            s.ep[name].append(ms)
            return r, len(r.content)
        except httpx.HTTPError as e:
            s.errs[f"{name} {type(e).__name__}"] += 1
            s.ep[name].append((time.perf_counter() - t) * 1000)
            return None, 0

    async def screen(s, name, calls):  # the calls a screen makes on open, in parallel like the browser
        t = time.perf_counter()
        await asyncio.gather(*(s.call(*c) for c in calls))
        s.scr[name].append((time.perf_counter() - t) * 1000)

    async def act(s):
        x, b, cu = s.x, R.choice(s.x["bks"]), R.choice(s.x["cus"])
        kind = R.choices(
            ["browse", "report", "write"], weights=[45 - WRITES, 55, WRITES] if FOCUS else [75 - WRITES, 25, WRITES]
        )[0]
        if kind == "browse":
            w = R.choice(
                ["bookings", "booking"] if FOCUS else ["home", "bookings", "booking", "customers", "customer", "dues"]
            )
            if S2 and w in S2_SCREENS:  # 5S S2: the one-call screens, as the new frontend opens them
                own = [("project-loans/reminders", "GET", "/api/project-loans/reminders/home"),
                       ("reports/presets", "GET", "/api/reports/presets")] if w == "home" and HOME_EXTRAS == "off" else []  # fmt: skip
                return await s.screen(w, S2_SCREENS[w](b) + own)
            await s.screen(w, {
                "home": [("home/bundle", "GET", "/api/home/bundle?period=month"),
                         ("notifications/unread", "GET", "/api/notifications/unread-count"),
                         ("agreement-desk/list", "GET", "/api/bookings/agreement-desk/list"),
                         ("universal/views", "GET", "/api/universal/views")],
                "bookings": [("bookings list", "GET", "/api/bookings?page=1&page_size=24&sort=-booking_date"),
                             ("projects", "GET", "/api/projects?page_size=100&with_total=false")],
                "booking": [("booking", "GET", f"/api/bookings/{b}"), ("booking/ledger", "GET", f"/api/bookings/{b}/ledger"),
                            ("booking/plan-timeline", "GET", f"/api/bookings/{b}/plan-timeline"),
                            ("booking/actions", "GET", f"/api/bookings/{b}/actions"),
                            ("booking/agreement", "GET", f"/api/bookings/{b}/agreement")],
                "customers": [("customers list", "GET", "/api/customers?page=1&page_size=24"),
                              ("customers total", "GET", "/api/customers?page_size=1&with_total=true"),
                              ("customers/segments", "GET", "/api/customers/segments")],
                "customer": [("customer", "GET", f"/api/customers/{cu}"), ("customer/panels", "GET", f"/api/customers/{cu}/panels")],
                "dues": [("demands/register", "GET", "/api/demands/register?page_size=50"),
                         ("demands/kpis", "GET", "/api/demands/kpis")],
            }[w])  # fmt: skip
        elif kind == "report":
            w = R.choices(
                ["hub", "v3", "universal", "book", "pdf", "fin"],
                weights=[30, 30, 25, 15, 0, 0] if FOCUS else [24, 32, 12, 4, 8, FIN],
            )[0]  # R4: --focus
            if w == "fin":  # A1-d (Q-128) + A2 (Q-135): Powerful FIN and CUS as the screen opens them, + odd PDF/Excel
                code = R.choice(["FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5", *(CUS and
                                 ["CUS-1", "CUS-2", "CUS-3", "CUS-4", "CUS-5"] or [])])  # fmt: skip
                sec = "cus" if code.startswith("CUS") else "fin"
                f = R.choice([{}, {"as_of": "2026-09-30"} if code in ("FIN-1", "FIN-3") else {}])
                calls = [(f"powerful {code}", "POST", f"/api/powerful/{sec}/{code}", {"filters": f})]
                if R.random() < 0.15:
                    fmt = R.choice(["pdf", "xlsx"])
                    calls.append(
                        (f"powerful {fmt}", "POST", f"/api/powerful/{sec}/{code}/export/{fmt}", {"filters": f})
                    )
                await s.screen(f"powerful {sec}", [("powerful/meta", "GET", "/api/powerful/meta"), *calls])
            elif w == "pdf":  # 5S S4 pocket 3: booking PDFs (statement / cost sheet / allotment) are CPU builds
                bk, doc = R.choice(x["bks"]), R.choice(["statement", "cost-sheet", "allotment"])
                await s.screen("booking pdf", [(f"{doc}.pdf", "GET", f"/api/bookings/{bk}/{doc}.pdf")])
            elif w == "hub":
                await s.screen("reports hub", [("universal/hub-figures", "GET", "/api/universal/hub-figures"),
                                               ("reports/data-quality", "GET", "/api/reports/data-quality"),
                                               ("reports/activity", "GET", "/api/reports/activity")])  # fmt: skip
            elif w == "v3":
                k = R.choice(x["keys"])
                await s.screen("v3 report", [(f"v3 {k}", "GET", f"/api/reports/v3/{k}?page_size=500")])
            elif w == "universal":
                pk = R.choice(x["presets"])
                await s.screen(
                    "universal", [("universal/run", "POST", "/api/universal/run", {"preset": pk, "filters": {}})]
                )
            else:
                t = time.perf_counter()
                r, _ = await s.call(
                    "books create",
                    "POST",
                    "/api/universal/books",
                    {"preset": "company", "format": "pdf", "filters": {}},
                )
                if r is not None and r.status_code in (200, 202):
                    bid = r.json()["id"]
                    for _ in range(240):
                        r2, _ = await s.call("books poll", "GET", f"/api/universal/books/{bid}")
                        if r2 is None or r2.json().get("status") in ("done", "failed"):
                            break
                        await asyncio.sleep(0.5)
                    await s.call("books file", "GET", f"/api/universal/books/{bid}/file")
                s.scr["book pdf"].append((time.perf_counter() - t) * 1000)
        else:
            w = R.choices(["payment", "customer", "stage"], weights=[70, 28, 2])[0]  # stage completion is rare
            if w == "payment":
                body = {"booking_id": b, "amount": R.choice([1000, 2500, 5000]), "payment_date": date.today().isoformat(),
                        "payment_mode_id": x["mode"], "allocation": "auto", "remarks": "S9 load lab"}  # fmt: skip
                key = os.urandom(8).hex()  # 5S S4: a 503 (shed / timeout) is retried with the SAME key, as the app does
                for _ in range(4):
                    r, _n = await s.call("payments create", "POST", "/api/payments", body, key)
                    if r is None or r.status_code != 503:
                        break
                    s.errs["payments 503 retried"] += 1
                    await asyncio.sleep(float(r.headers.get("retry-after", "2")))
            elif w == "customer":
                body = {"salutation": "Mr", "full_name": f"Lab User {R.randint(1, 10**6)}", "phone": f"9{R.randint(10**8, 10**9 - 1)}",
                        "email": f"lab{R.randint(1, 10**9)}@example.in"}  # fmt: skip
                await s.screen("write customer", [("customers create", "POST", "/api/customers", body)])
            else:
                blk = R.choice(x["blocks"])
                await s.screen(
                    "write stage",
                    [
                        (
                            "stage complete",
                            "POST",
                            f"/api/blocks/{blk}/milestones/{R.randint(1, 3)}/complete",
                            {"completed_on": date.today().isoformat()},
                        )
                    ],
                )


def pct(v, p):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(p * (len(v) - 1)))]) if v else None


async def step(lab, users, secs, proc):
    end = time.monotonic() + secs

    async def vu():
        await asyncio.sleep(R.uniform(0, 3))
        while time.monotonic() < end:
            await lab.act()
            await asyncio.sleep(R.uniform(1, 4))  # think time

    cpu, rss = [], []
    ps = [x for p in proc for x in tree(p)]
    for p in ps:
        p.cpu_percent(None)
    st0 = MC.admin.command("serverStatus")["opcounters"]

    async def sampler():
        while time.monotonic() < end:
            await asyncio.sleep(2)
            cpu.append(sum(p.cpu_percent(None) for p in ps if p.is_running()))
            rss.append(sum(p.memory_info().rss for p in ps if p.is_running()) / 2**20)

    t0 = time.monotonic()
    await asyncio.gather(sampler(), *(vu() for _ in range(users)))
    st1 = MC.admin.command("serverStatus")["opcounters"]
    el = time.monotonic() - t0
    ops = {k: round((st1[k] - st0[k]) / el, 1) for k in ("query", "insert", "update", "getmore", "command")}
    return {"cpu_avg": round(sum(cpu) / max(1, len(cpu))), "cpu_max": round(max(cpu or [0])),
            "rss_mb_max": round(max(rss or [0])), "mongo_ops_s": ops}  # fmt: skip


def phones(n, base, out):
    return [subprocess.Popen([sys.executable, os.path.join(TOOLS, "speed_baseline.py"), base, f"{out}.phone{i}.md"],
                             cwd=BACKEND, stdout=open(f"{out}.phone{i}.log", "w"), stderr=subprocess.STDOUT)  # noqa: SIM115
            for i in range(n)]  # fmt: skip


def fd_guard():  # mongod ships with a 1024 soft nofile limit; extra scratch DBs cross it and mongod aborts (SIGABRT)
    for pid in subprocess.run(["pgrep", "-x", "mongod"], capture_output=True, text=True).stdout.split():
        subprocess.run(["prlimit", "--pid", pid, "--nofile=65536:1048576"], check=False)


async def main(a):
    fd_guard()
    before = q96()
    MC.drop_database(DB)
    subprocess.run(["mongorestore", "--uri", os.environ["MONGO_URL"], "--gzip", f"--archive={a.archive}", "--drop", "--quiet",
                    f"--nsFrom={a.src}.*", f"--nsTo={DB}.*"], check=False)  # 4 known duplicate-key docs in the archive  # fmt: skip
    proc = [start(a.workers, a.backend, PORT + 10 * i, a.redis) for i in range(a.copies)]
    prox = subprocess.Popen(
        [sys.executable, os.path.join(TOOLS, "lab", "lab_proxy.py"), str(PROXY), str(PORT)], start_new_session=True
    )
    summary = []
    try:
        async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{PORT}", timeout=120,
                                     limits=httpx.Limits(max_connections=200)) as c:  # fmt: skip
            h = {"X-Rate-Limit-Bypass": BYPASS}
            tok = (
                await c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD}, headers=h)
            ).json()
            h["Authorization"] = f"Bearer {tok['access_token']}"
            cs = [c] + [httpx.AsyncClient(base_url=f"http://127.0.0.1:{PORT + 10 * i}", timeout=120,
                                          limits=httpx.Limits(max_connections=200)) for i in range(1, a.copies)]  # fmt: skip
            d = MC[DB]
            sys.path.insert(0, BACKEND)
            from reports_v3.registry import REGISTRY

            ctx = {"bks": [x["id"] for x in d.bookings.find({"status": "Active"}, {"id": 1}).limit(400)],
                   "cus": [x["id"] for x in d.customers.find({}, {"id": 1}).limit(400)],
                   "blocks": [x["id"] for x in d.blocks.find({}, {"id": 1})],
                   "mode": d.payment_modes.find_one({"code": "CASH"})["id"], "keys": sorted(REGISTRY),
                   "presets": list((await c.get("/api/universal/meta", headers=h)).json().get("presets", {})) or ["company"]}  # fmt: skip
            counts = {
                k: d[k].estimated_document_count()
                for k in ("projects", "blocks", "flats", "customers", "bookings", "payments", "leads")
            }
            for users in a.steps:
                lab = Lab(cs, h, ctx)
                ph = phones(3, f"http://127.0.0.1:{PROXY}", a.out) if users == a.phones_at else []
                res = await step(lab, users, a.secs, proc)
                for p in ph:
                    p.wait(timeout=900)
                n = sum(len(v) for v in lab.ep.values())
                over = [k for k, v in lab.scr.items() if (pct(v, 0.95) or 0) > BUDGET["screen_ms"]]
                summary.append({"users": users, "requests": n, "rps": round(n / a.secs, 1), "errors": sum(lab.errs.values()),
                                "err_detail": dict(lab.errs), **res, "screens_over_budget": over,
                                "screens": {k: [len(v), pct(v, .5), pct(v, .95), pct(v, .99)] for k, v in sorted(lab.scr.items())},
                                "screens_raw": {k: [round(x, 1) for x in v] for k, v in sorted(lab.scr.items())},  # pooling A/B runs
                                "endpoints": {k: [len(v), pct(v, .5), pct(v, .95), pct(v, .99), pct(lab.sv[k], .95), pct(lab.dbq[k], .95)]
                                              for k, v in sorted(lab.ep.items())}})  # fmt: skip
                print(
                    json.dumps(
                        {k: v for k, v in summary[-1].items() if k not in ("screens", "endpoints", "screens_raw")}
                    ),
                    flush=True,
                )
            settled = (
                quiesce()
            )  # 5S S4: never copy a DB whose read-model flush is still landing (mongodump is not a snapshot)
            print(f"read models settled before the tie-out copy: {settled}", flush=True)
            r = subprocess.run(
                ["bash", os.path.join(TOOLS, "run_tieout_copy.sh"), DB, "8072", f"{a.out}.tieout.log"],
                capture_output=True,
                text=True,
            )
            dups = duplicates()
            tie = (
                open(f"{a.out}.tieout.log").read().strip().splitlines()[-2:]
                if os.path.exists(f"{a.out}.tieout.log")
                else [r.stdout[-200:]]
            )
    finally:
        for p in (*proc, prox):
            try:
                os.killpg(p.pid, 15)
            except ProcessLookupError:
                pass
        time.sleep(3)
        MC.drop_database(DB)
    after = q96()
    write(a, counts, summary, tie + [f"Duplicates (must all be 0): {dups}"], before, after)


def duplicates() -> dict:
    """5S S4: after the writes (with 503 retries) — no receipt or bill was made twice."""
    d = MC[DB]

    def n(coll, keys, match):
        g = {k: f"${k}" for k in keys}
        return len(list(d[coll].aggregate([{"$match": match}, {"$group": {"_id": g, "n": {"$sum": 1}}}, {"$match": {"n": {"$gt": 1}}}])))  # fmt: skip

    return {
        "receipt idempotency keys": n("payments", ["idempotency_key"], {"idempotency_key": {"$type": "string"}}),
        "receipt numbers": n("payments", ["receipt_number"], {"receipt_number": {"$type": "string"}}),
        "bill numbers": n("demands", ["demand_number"], {"demand_number": {"$type": "string"}}),
        "bills per booking + stage": n("demands", ["booking_id", "installment_seq", "trigger_stage_id"],
                                       {"voided": {"$ne": True}, "trigger_stage_id": {"$type": "string"}}),
    }  # fmt: skip


def write(a, counts, summary, tie, before, after):
    L = [f"# S9 load lab — {a.label} — workers={a.workers}",
         f"Data: `{a.src}` copy → {counts}. Steps {a.steps} × {a.secs} s, think 1–4 s, mix 60 % browse / 25 % reports "
         f"(one in five Powerful Financials) / 15 % writes; "
         f"3 phones (Fast 4G, 4× CPU) at {a.phones_at} users. Host CPUs: {os.cpu_count()} (unpinned).", "",
         "| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |",
         "|---|---|---|---|---|---|---|"]  # fmt: skip
    for s in summary:
        o = s["mongo_ops_s"]
        L.append(f"| {s['users']} | {s['rps']} | {s['errors']} {s['err_detail'] or ''} | {s['cpu_avg']} / {s['cpu_max']} | {s['rss_mb_max']} | "
                 f"{o['query']} / {o['insert']} / {o['update']} / {o['command']} | {', '.join(s['screens_over_budget']) or '—'} |")  # fmt: skip
    for s in summary:
        L += [
            "",
            f"## {s['users']} users — screens (n, p50, p95, p99 ms)",
            "| Screen | n | p50 | p95 | p99 |",
            "|---|---|---|---|---|",
        ]
        L += [f"| {k} | {v[0]} | {v[1]} | {v[2]} | {v[3]} |" for k, v in s["screens"].items()]
        L += ["", "| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |", "|---|---|---|---|---|---|---|"]
        L += [
            f"| {k} | {v[0]} | {v[1]} | {v[2]} | {v[3]} | {v[4]} | {v[5]} |"
            for k, v in sorted(s["endpoints"].items(), key=lambda x: -(x[1][2] or 0))
        ]
    L += ["", f"Ledger tie-out inside the lab DB after the writes: {' '.join(tie)}",
          f"test_database untouched: Q-96 before `{before[0]}` / after `{after[0]}`; collection counts equal: {before[1] == after[1]}",
          f"Scratch DB `{DB}` dropped: {DB not in MC.list_database_names()}"]  # fmt: skip
    open(a.out, "w").write("\n".join(L) + "\n")
    json.dump(summary, open(a.out.replace(".md", ".json"), "w"))
    print("\n".join(L[-3:]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--steps", default="1,10,25,50")
    ap.add_argument("--secs", type=int, default=120)
    ap.add_argument("--phones-at", type=int, default=25)
    ap.add_argument("--out", required=True)
    ap.add_argument("--writes", type=int, default=15)
    ap.add_argument("--fin", type=int, default=20)
    ap.add_argument("--cus", action="store_true")
    ap.add_argument(
        "--focus", action="store_true"
    )  # R4: only the flagged screens (bookings, booking, hub, v3, universal, book pdf)
    ap.add_argument("--copies", type=int, default=1)  # several backends on one DB, requests spread across them
    ap.add_argument("--redis", default=None)  # e.g. redis://127.0.0.1:6390/0 (local lab Redis only)
    ap.add_argument("--s2", action="store_true")
    ap.add_argument(
        "--home-extras", default="on", choices=["on", "off"]
    )  # 5S S2: open Home / bookings / booking the one-call way
    ap.add_argument("--backend", default=BACKEND)  # a git worktree gives the before-numbers
    a = ap.parse_args()
    a.steps = [int(x) for x in a.steps.split(",")]
    WRITES, S2, HOME_EXTRAS, FIN, CUS, FOCUS = a.writes, a.s2, a.home_extras, a.fin, a.cus, a.focus
    asyncio.run(main(a))
