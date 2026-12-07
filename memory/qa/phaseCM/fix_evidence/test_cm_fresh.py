# CM JRN-725 freshness probe (untracked): 20 trials, one booking each the way the matrix setup books (World.book),
# ms from the POST's response (commit) to first visibility on home_widgets / home_trends / status_counters.
import json
import os
import time

from tests.conftest import BASE
from tools import connection_matrix as cm

N = int(os.environ.get("CM_TRIALS", "20"))
CAP_S = 60.0


def test_cm_freshness(admin_headers):
    api = cm.Api(BASE, admin_headers)
    w = cm.World(api)
    out = []
    for i in range(N):
        api.post("/admin/ops/after-commit/drain")
        time.sleep(4.0)  # the previous trial's debounced flush has finished
        ctx = w.ctx(fid=None)
        h0, t0, s0 = cm.s_home(api, ctx), cm.s_trends(api, ctx), cm.s_status(api, ctx)  # warm reads, as the matrix does
        ts = time.time()
        c = w.book()
        tc = time.time()
        want = {
            "home_widgets": lambda: cm.s_home(api, ctx)["bookings"] >= h0["bookings"] + 1,
            "home_trends": lambda: cm.s_trends(api, ctx)["bookings"] >= t0["bookings"] + 1,
            "status_counters.tower": lambda: cm.s_status(api, ctx)["tower_bookings"] >= s0["tower_bookings"] + 1,
            "status_counters.project": lambda: cm.s_status(api, ctx)["project_bookings"] >= s0["project_bookings"] + 1,
        }
        seen = {}
        while len(seen) < len(want) and time.time() - tc < CAP_S:
            for k, f in want.items():
                if k not in seen and f():
                    seen[k] = round((time.time() - tc) * 1000)
            time.sleep(0.1)
        row = {"i": i, "bid": c["bid"], "post_ms": round((tc - ts) * 1000), "commit_wall": round(tc, 4), "ms": seen,
               "missed": sorted(set(want) - set(seen))}
        out.append(row)
        print(json.dumps(row), flush=True)
    with open(os.path.join(os.environ["CM_OUT"], "freshness.json"), "w") as fh:
        json.dump(out, fh, indent=1)
