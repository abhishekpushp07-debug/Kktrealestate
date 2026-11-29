"""Write security/report_access_matrix.json: for every Phase 3F report, the permissions that open it and the one that exports it."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from reports_v3.registry import REGISTRY  # noqa: E402

out = {
    k: {"view": [s["permission"], *s.get("permission_any", [])], "export": s["export_permission"]}
    for k, s in sorted(REGISTRY.items())
}
path = os.path.join(os.path.dirname(__file__), "..", "security", "report_access_matrix.json")
json.dump(out, open(path, "w"), indent=1, sort_keys=True)
print(f"{len(out)} reports → {path}")

# B1b REQ-907: every report's own codes beside today's shared ones (Powerful, classic v3, Universal)
from report_codes import POWERFUL, classic_code  # noqa: E402
from services.report_access import gate  # noqa: E402

own = {c: {"own_view": gate(c)[1], "shared_view": list(gate(c)[0])} for c, _n in POWERFUL}
for k, s in sorted(REGISTRY.items()):
    sh, ov = gate(k, s)
    own[k] = {"own_view": ov, "shared_view": list(sh), "own_export": ov and classic_code(k, "export"),
              "shared_export": [s["export_permission"], *s.get("export_any", ())]}  # fmt: skip
own["universal"] = {"own_view": gate("universal")[1], "shared_view": list(gate("universal")[0])}
path = os.path.join(os.path.dirname(__file__), "..", "security", "report_own_codes.json")
json.dump(own, open(path, "w"), indent=1, sort_keys=True)
print(f"{len(own)} reports → {path}")
