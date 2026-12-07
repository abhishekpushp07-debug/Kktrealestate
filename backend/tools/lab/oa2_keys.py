"""phase-oa2: link two KKT people's phones on a lab copy and write their device keys for the isolation proof
(Owner with P5, accounts made P5-less). python tools/lab/oa2_keys.py --base URL --db DB --out keys.json"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import Lab  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "accounts"))
    Path(a.out).write_text(json.dumps({w: L.link(w, f"dev-proof-{w}-0001") for w in ("owner", "accounts")}))
    print("keys written")
