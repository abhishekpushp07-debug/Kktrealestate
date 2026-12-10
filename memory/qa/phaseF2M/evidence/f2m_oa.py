"""F2M lab: owner-app FIN-2 answers on one tree. python f2m_oa.py BASE DB OUT.json (scratch copy only)."""

import json
import sys

sys.path.insert(0, "/root/f2mwt/backend")
from tools.lab.oa2_common import Lab, app_params  # noqa: E402

WINDOWS = [("2026-09-01", "2026-09-01"), ("2026-10-01", "2026-10-03"), ("2026-11-01", "2026-11-30"), ("2026-12-01", "2026-12-09")]
lab = Lab(sys.argv[1], sys.argv[2])
lab.people(("owner",))
key = lab.link("owner", "f2m-device-1")
out = {}
for fr, to in WINDOWS:
    for level in ("company", None):
        st, js, _ = lab.app(key, "FIN-2", app_params({"from_date": fr, "to_date": to}, level=level))
        out[f"{fr}..{to}/{level}"] = {"status": st, "body": js}
json.dump(out, open(sys.argv[3], "w"), sort_keys=True)
print("dumped", len(out), {k: v["status"] for k, v in out.items()})
