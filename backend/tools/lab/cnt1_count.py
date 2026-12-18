"""CNT1 count (read-only, copy only): how many blocks have unit_counts that differ from a recount of their flats.
python tools/lab/cnt1_count.py --db DB --out F"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only
    from services.counters import repair_drift

    out = asyncio.run(repair_drift(dry=True))
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
