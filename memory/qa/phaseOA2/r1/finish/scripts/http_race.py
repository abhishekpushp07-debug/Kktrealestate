"""oa2r1f: over HTTP, phones that give up while waiting in the owner-app line must leave nothing behind.
40 phones fire cold report calls at once on a 1-worker lab server (gate_srv:app); most hang up mid-wait (client timeouts
0.3–4 s). After the server has settled: semaphores back to max, running = waiting = 0, and a normal call gets 200 at once."""

import json
import random
import sys
import threading
import time
from pathlib import Path

import requests

sys.path.insert(0, "/root/oa2wt/backend/tools/lab")
from oa2_common import V1, Lab, app_params  # noqa: E402
from oa2r1_lab import cold_filters  # noqa: E402

base, db, out = sys.argv[1], sys.argv[2], sys.argv[3]
random.seed(7)
L = Lab(base, db)
L.people(("owner", "admin"))
key = L.link("owner", "dev-r1f-race")
H = {"Authorization": "Bearer " + key}
R = {"rounds": []}


def gates():
    return requests.get(base + "/api/_lab/gates", timeout=30).json()


def phone(i, res):
    rid = ["fin-1", "fin-2", "fin-3", "inv-1", "prj-1"][i % 5]
    to = None if i % 5 == 0 else random.uniform(0.3, 4.0)  # 4 of 5 hang up while waiting
    try:
        r = requests.get(base + f"{V1}/reports/{rid}", params=app_params(cold_filters(rid, 3000 + i)), headers=H, timeout=to)
        res.append(r.status_code)
    except requests.exceptions.Timeout:
        res.append("hung_up")
    except requests.ConnectionError as e:
        res.append("conn:" + type(e).__name__)


ok_all = True
for rnd in range(3):
    res = []
    ts = [threading.Thread(target=phone, args=(rnd * 100 + i, res)) for i in range(40)]
    [t.start() for t in ts]
    time.sleep(0.5)
    mid = gates()  # while phones wait
    [t.join() for t in ts]
    time.sleep(12)  # every abandoned call ends server-side (5 s bound + work)
    after = gates()
    t = time.perf_counter()
    r = requests.get(base + f"{V1}/reports/inv-1", params=app_params(cold_filters("inv-1", 9000 + rnd)), headers=H, timeout=60)
    ms = round((time.perf_counter() - t) * 1000)
    ok = (after["sem"] == after["max"] and after["turn"]["running"] == after["turn"]["waiting"] == 0
          and after["cold"]["running"] == after["cold"]["waiting"] == 0 and r.status_code == 200 and ms < 2000
          and mid["turn"]["waiting"] > 0)  # fmt: skip
    ok_all &= ok
    row = {"round": rnd, "clients": {str(s): res.count(s) for s in set(res)}, "mid": mid, "after": after,
           "normal_call": r.status_code, "normal_ms": ms, "ok": ok}  # fmt: skip
    R["rounds"].append(row)
    print(("PASS " if ok else "FAIL ") + json.dumps(row)[:600], flush=True)
R["PASS"] = ok_all
Path(out).write_text(json.dumps(R, indent=1))
print("HTTP_RACE", "PASS" if ok_all else "FAIL")
