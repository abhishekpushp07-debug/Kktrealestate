"""B2-r1: the unfiltered (≤20k-row) PDF + Excel exports on preview — time, backend RSS peak, every page checked."""

import io
import os
import subprocess
import threading
import time

import requests
from openpyxl import load_workbook
from pymongo import MongoClient
from pypdf import PdfReader

API = "http://localhost:8001/api"
PW = os.environ["DEMO_PASSWORD"]
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
_tok = requests.post(f"{API}/auth/login", json={"email": "tscheck.b2owner@kkt.in", "password": PW}).json()[
    "access_token"
]
h = {"Authorization": "Bearer " + _tok}


def worker() -> str:
    """The uvicorn --reload worker (spawn_main child), re-found each time because a reload replaces it."""
    top = subprocess.check_output(["pgrep", "-f", "uvicorn server:app --host 0.0.0.0 --port 8001"]).split()[0].decode()
    for c in subprocess.run(["pgrep", "-P", top], capture_output=True, text=True).stdout.split():
        if b"spawn_main" in open(f"/proc/{c}/cmdline", "rb").read():
            return c
    return top


def rss():
    try:
        return int(next(x for x in open(f"/proc/{worker()}/status") if x.startswith("VmRSS")).split()[1]) // 1024
    except (FileNotFoundError, StopIteration):
        return 0


for fmt, filters in (("pdf", {}), ("pdf", {"kinds": "edited"}), ("xlsx", {})):
    base, peak, stop = rss(), [0], [False]

    def sample(stop=stop, peak=peak):
        while not stop[0]:
            peak[0] = max(peak[0], rss())
            time.sleep(0.2)

    threading.Thread(target=sample, daemon=True).start()
    t = time.perf_counter()
    j = requests.post(f"{API}/history/exports", json={"format": fmt, "filters": filters}, headers=h).json()
    while (s := requests.get(f"{API}/history/exports/{j['id']}", headers=h).json())["status"] == "running":
        time.sleep(1)
    secs = round(time.perf_counter() - t, 1)
    stop[0] = True
    assert s["status"] == "ready", s
    data = requests.get(f"{API}/history/exports/{j['id']}/file", headers=h).content
    if fmt == "pdf":
        pages = PdfReader(io.BytesIO(data)).pages
        n = len(pages)
        bad = [
            i + 1
            for i, p in enumerate(pages)
            if f"Page {i + 1} of {n}" not in (tx := p.extract_text()) or "Filters —" not in tx
        ]
        info = f"{n} pages, pages missing 'Page x of {n}' or the filters line: {bad[:5]} ({len(bad)})"
    else:
        ws = load_workbook(io.BytesIO(data), read_only=True).active
        info = f"{ws.max_row - 4} data rows"
    audited = bool(DB.audit_logs.find_one({"action": "history.export", "entity_id": j["id"]}))
    print(f"{fmt} {filters or 'unfiltered'}: {s['rows']} rows · {secs} s · {len(data) // 1024} KB · backend RSS {base} → peak "
          f"{peak[0]} MB (+{peak[0] - base}) · {info} · history.export row: {audited}")  # fmt: skip
