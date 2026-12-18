"""FLK1 (receipt): does a receipt download that overlaps a ledger rebuild of its booking give other bytes?
On a fresh copy only. Thread A: GET /api/payments/{pid}/receipt.pdf in a loop; thread B: services.ledger.rebuild(bid) in a
loop (what any write on the booking does). Counts distinct PDF hashes with and without B.
python tools/lab/flk1_receipt.py --base URL --db DB --out F.json"""

import argparse
import asyncio
import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bka5a_lab import setup


def text(pdf: bytes) -> str:
    import io

    from pypdf import PdfReader

    return " ".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only (refuses the preview)
    L = setup(a)
    pay = L.db.payments.find_one(
        {"company_id": L.home, "status": "Cleared", "receipt_number": {"$ne": None}}, sort=[("id", 1)]
    )
    pid, bid = pay["id"], pay["booking_id"]

    def grab(n):
        out = []
        for _ in range(n):
            r = L.s.get(
                L.B + f"/api/payments/{pid}/receipt.pdf",
                headers={"Authorization": "Bearer " + L.tok["owner"]},
                timeout=60,
            )
            out.append(
                (r.status_code, hashlib.sha256(r.content).hexdigest()[:16], "after this receipt" in text(r.content))
            )
        return out

    quiet = grab(30)
    stop = threading.Event()

    def rebuilds():
        os.environ["DB_NAME"] = a.db
        from services.ledger import rebuild

        async def go():
            n = 0
            while not stop.is_set():
                await rebuild(bid)
                n += 1
            return n

        rebuilds.n = asyncio.run(go())

    t = threading.Thread(target=rebuilds)
    t.start()
    time.sleep(0.5)
    busy = grab(60)
    stop.set()
    t.join()
    res = {"payment": pid, "quiet": {"hashes": sorted({h for _, h, _ in quiet}), "statuses": sorted({s for s, _, _ in quiet})},
           "busy": {"hashes": sorted({h for _, h, _ in busy}), "statuses": sorted({s for s, _, _ in busy}), "rebuilds": getattr(rebuilds, "n", 0),
                    "with_position": sum(1 for *_, p in busy if p), "without_position": sum(1 for *_, p in busy if not p)}}  # fmt: skip
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
