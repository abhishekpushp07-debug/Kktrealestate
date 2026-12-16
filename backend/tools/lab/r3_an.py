import glob
import json
import statistics as S
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "/root/kkt_qa_archive/phase-a2/r3"


def pct(a, p):
    a = sorted(a)
    return a[min(len(a) - 1, int(p / 100 * len(a)))] if a else None


def arm(name):
    rows, lag, gcs, cpu, n_all, orphan = [], [], [], [], 0, []
    for f in sorted(glob.glob(f"{D}/{name}_*.prof.json")):
        d = json.load(open(f))
        rows += [r for r in d["req"] if r[0] == "/api/bookings"]
        lag += d["lag"]
        gcs.append(d["gc"])
        cpu.append(d["cpu_s"] / max(1, len(d["req"])) * 1000)
        n_all += len(d["req"])
        orphan.append(d["orphan"])
    w = [r[1] for r in rows]
    tail = [r for r in rows if r[1] >= pct(w, 95)]
    body = [r for r in rows if r[1] < pct(w, 50)]
    return {
        "n": len(rows), "p50": pct(w, 50), "p95": pct(w, 95), "p99": pct(w, 99),
        "mongo_n": S.mean(r[2] for r in rows), "mongo_ms_p50": pct([r[3] for r in rows], 50),
        "mongo_ms_tail": S.mean(r[3] for r in tail), "thread_cpu_tail": S.mean(r[4] for r in tail),
        "thread_cpu_body": S.mean(r[4] for r in body), "wall_tail": S.mean(r[1] for r in tail),
        "lag_p95": pct(lag, 95), "lag_p99": pct(lag, 99), "lag_max": max(lag),
        "gc_ms_per_run": S.mean(g["ms"] for g in gcs), "gc2_per_run": S.mean(g["n2"] for g in gcs),
        "gc_max_ms": max(g["max_ms"] for g in gcs), "cpu_ms_per_req": S.mean(cpu), "reqs": n_all,
    }  # fmt: skip


for a in ("before", "after"):
    print(a, json.dumps({k: (round(v, 1) if isinstance(v, float) else v) for k, v in arm(a).items()}))
