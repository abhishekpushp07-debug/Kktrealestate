"""B4 Q-185 / Q-186 (lab): hot-read p95 of Home bundle, one booking and one Powerful report — 400 trials each with no
backup and 400 while "Back up to Supabase now" runs on the 1,500-booking volume copy — and the backend worker's peak
extra RSS during the backup. Fake Emergent store + fake Supabase: nothing real is written.
  python tools/lab/b4_speed.py --out /root/kkt_qa_archive/phase-b4/speed.txt"""

import argparse
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import httpx  # noqa: E402

from tools import fake_storage, fake_supabase  # noqa: E402
from tools.lab.r3_speed_ab import login, pct, start  # noqa: E402

PORT, DB, N = 8052, "kkt_b4_speed", 400


def rss(pid: int) -> float:
    with open(f"/proc/{pid}/status") as f:
        return next(int(x.split()[1]) / 1024 for x in f if x.startswith("VmRSS"))


def child_rss() -> float:
    tot = 0.0
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            if b"services.backup_child" in open(f"/proc/{pid}/cmdline", "rb").read():
                tot += rss(int(pid))
        except OSError:
            continue
    return tot


def trials(c, bk, n):
    out = {"Home bundle": [], "booking detail": [], "Powerful FIN-1": []}
    for _ in range(n):
        for name, fn in (("Home bundle", lambda: c.get("/api/home/bundle")),
                         ("booking detail", lambda: c.get(f"/api/bookings/{bk}")),
                         ("Powerful FIN-1", lambda: c.post("/api/powerful/fin/FIN-1", json={"filters": {}}))):  # fmt: skip
            t = time.perf_counter()
            r = fn()
            assert r.status_code == 200, (name, r.status_code, r.text[:200])
            out[name].append((time.perf_counter() - t) * 1000)
    return out


def main(out_path: str) -> None:
    fake_storage.use_fake()
    fake_supabase.use_fake()
    p = start("/app/backend", DB, PORT)
    base = f"http://127.0.0.1:{PORT}"
    try:
        c = httpx.Client(base_url=base, headers=login(base), timeout=120)
        bk = c.get("/api/bookings", params={"page_size": 5}).json()["items"][0]["id"]
        trials(c, bk, 5)  # warm
        base_rss, peak, kid, busy = rss(p.pid), [0.0], [0.0], {"on": True}
        idle = {k: [] for k in ("Home bundle", "booking detail", "Powerful FIN-1")}
        while len(idle["Home bundle"]) < N:  # same pacing as during the backup: 20 trials, then one status read
            for k, v in trials(c, bk, 20).items():
                idle[k] += v
            c.get("/api/admin/backup/now/none")

        def watch():
            while busy["on"]:
                peak[0] = max(peak[0], rss(p.pid))
                kid[0] = max(kid[0], child_rss())
                time.sleep(0.2)

        threading.Thread(target=watch, daemon=True).start()
        runs, during = [], {k: [] for k in idle}
        while min(len(v) for v in during.values()) < N:
            r = c.post("/api/admin/backup/supabase-now")
            if r.status_code == 202:
                runs.append(r.json()["id"])
            while (
                c.get(f"/api/admin/backup/now/{runs[-1]}").json()["state"] == "running"
                and len(during["Home bundle"]) < N
            ):
                for k, v in trials(c, bk, 20).items():
                    during[k] += v
            while c.get(f"/api/admin/backup/now/{runs[-1]}").json()["state"] == "running":
                time.sleep(1)
        busy["on"] = False
        last = c.get(f"/api/admin/backup/now/{runs[-1]}").json()
        lines = [f"Q-185/186 on the volume copy · {N} trials each · backups run: {len(runs)}"]
        lines.append(
            f"backup: {last.get('size')} bytes · Supabase {last.get('secondary', {}).get('n_parts')} parts"
            f" · verified {last.get('verified')} / {last.get('secondary', {}).get('verified')}"
        )
        worst = 0.0
        for k in idle:
            a, b = pct(idle[k], 0.95), pct(during[k], 0.95)
            worst = max(worst, (b - a) * 100 / a)
            lines.append(
                f"{k:16} p95 {a} → {b} ms ({(b - a) * 100 / a:+.1f}%) · p50 {pct(idle[k], 0.5)} → {pct(during[k], 0.5)}"
            )
        slow = lambda v: sum(x > 14 for x in v) * 100 / len(v)  # noqa: E731
        lines.append(
            f"Home bundle share of requests on its slower (~15 ms) path: idle {slow(idle['Home bundle']):.1f}% · during {slow(during['Home bundle']):.1f}%"
        )
        lines.append(f"Q-185 worst p95 increase: {worst:+.1f}% (Must ≤ 30, Plan ≤ 10)")
        lines.append(
            f"Q-186 backend RSS {base_rss:.0f} MB → peak {peak[0]:.0f} MB: extra {peak[0] - base_rss:.0f} MB"
            f" · backup child process peak {kid[0]:.0f} MB (Must ≤ 400, Plan ≤ 200 extra)"
        )
        open(out_path, "w").write("\n".join(lines) + "\n")
        print("\n".join(lines))
    finally:
        os.killpg(p.pid, 15)
        httpx.Client().close()
        os.system(f"mongosh --quiet \"{os.environ['MONGO_URL']}/{DB}\" --eval 'db.dropDatabase()' > /dev/null")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    main(ap.parse_args().out)
