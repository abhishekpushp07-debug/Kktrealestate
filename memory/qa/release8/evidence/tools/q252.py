"""OA2-r1: Q-248/Q-252 only (website p95: base vs 20 devices × 60/min vs website-only control) via oa2_speed.q248."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend/tools/lab")
from oa2_common import V1, Lab  # noqa: E402
from oa2_speed import clones, q248  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--base", required=True)
ap.add_argument("--db", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--secs", type=int, default=60)
a = ap.parse_args()
L = Lab(a.base, a.db)
L.people(("owner", "admin"))
k0 = L.link("owner", "dev-q252-0")
L.opt = L.call("GET", V1 + "/catalog", k0)[1]["options"]
keys = [L.link("x", f"dev-q252-{i:02d}", phone=ph) for i, ph in enumerate(p for p in clones(L, 7) for _ in range(3))][:20]
R = q248(L, keys, a.secs)
Path(a.out).write_text(json.dumps(R, indent=1))
print("all_change_pct", R["all_change_pct"], "base", R["all_base_p95"], "load", R["all_load_p95"], "web_ctl", R["all_web_change_pct"],
      "load_calls", R["load_calls"], {k: v["change_pct"] for k, v in R["screens"].items()})  # fmt: skip
