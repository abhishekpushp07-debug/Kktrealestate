"""phase-oa1 Q-235: no device key, poll secret or PIN in the DB as written, the server log, history, ops/metrics or the
website's own answers. python tools/lab/oa1_grep.py --secrets F.secrets --dump DIR --log LOG --web A.json B.json --out F"""

import argparse
import json
import re
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--secrets", required=True)
ap.add_argument("--dump", required=True)
ap.add_argument("--log", required=True)
ap.add_argument("--web", nargs="*", default=[])
ap.add_argument("--pin", default="582913")
ap.add_argument("--out", required=True)
a = ap.parse_args()
keys = [s for s in Path(a.secrets).read_text().split("\n") if s and s != a.pin]
files = sorted(Path(a.dump).rglob("*.bson")) + [Path(a.log)] + [Path(w) for w in a.web]
hits = {}
for f in files:
    b = f.read_bytes()
    n = sum(1 for s in keys if s.encode() in b) + len(re.findall(re.escape(a.pin).encode(), b))
    if n:
        hits[str(f)] = n
rep = {"secrets_checked": len(keys) + 1, "files": len(files), "collections": len([f for f in files if f.suffix == ".bson"]), "hits": hits,
       "PASS": not hits}  # fmt: skip
Path(a.out).write_text(json.dumps(rep, indent=1))
Path(a.secrets).unlink()  # the lab's own list of secrets goes as soon as it has been used
print(json.dumps(rep))
