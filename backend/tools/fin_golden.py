"""A2 Q-140: Financials golden — every FIN report JSON over a filter matrix, every drill, meta, PDF text and Excel
cells, as admin and as an Account-only user. Diff with `tools/golden.py diff`.
  python tools/fin_golden.py --base http://127.0.0.1:8061 --out a.json.gz"""

import argparse
import gzip
import io
import json
import os
import sys

import httpx
import openpyxl
from _env import DEMO_PASSWORD, scratch_only
from golden import AS_OF, norm, pdf_text

CODES = ("FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5")
BYS = ("tower", "project", "all", "day", "bank", "mode", "kind", "band", "booking", "flow", "month", "rate", "bucket")
USERS = ("admin@kkt.in", "accounts.ao@kkt.in")


def xlsx_cells(b: bytes) -> dict:
    wb = openpyxl.load_workbook(io.BytesIO(b))
    return {ws.title: [[c for c in row] for row in ws.iter_rows(values_only=True)] for ws in wb}


def matrix(meta: dict) -> list[dict]:
    ids = lambda k: [o if isinstance(o, str) else o.get("id") for o in (meta.get(k) or [])][:2]  # noqa: E731
    out = [{}, {"as_of": "2026-09-30"}, {"from_date": "2026-04-01", "to_date": "2026-10-31"}]
    for k in ("projects", "towers", "flat_types", "customer_type", "modes", "statuses"):
        v = [x for x in ids(k) if x]
        if v:
            out.append({k: v})
    return out


def dump(base: str, out: str):
    h = {
        "X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local"),
        "x-as-of": AS_OF,
    }
    res = {}
    for who in USERS:
        c = httpx.Client(base_url=base, timeout=300, headers=h)
        r = c.post("/api/auth/login", json={"email": who, "password": DEMO_PASSWORD})
        c.headers["Authorization"] = f"Bearer {r.json()['access_token']}"
        meta = c.get("/api/powerful/meta").json()
        res[f"{who}/meta"] = norm(meta)
        res[f"{who}/views"] = c.get("/api/powerful/views").status_code
        fs = matrix(meta)
        res[f"{who}/matrix"] = fs
        for code in CODES:
            for i, f in enumerate(fs):
                r = c.post(f"/api/powerful/fin/{code}", json={"filters": f})
                res[f"{who}/{code}/{i}"] = {
                    "status": r.status_code,
                    "body": norm(r.json()),
                    "rows": r.headers.get("X-Fin-Rows") is not None,
                }
                if i > 1:
                    continue
                for by in BYS:
                    d = c.post(f"/api/powerful/fin/{code}/drill", json={"filters": f, "by": by})
                    res[f"{who}/{code}/{i}/drill/{by}"] = {"status": d.status_code, "body": norm(d.json())}
                for fmt in ("pdf", "xlsx"):
                    e = c.post(f"/api/powerful/fin/{code}/export/{fmt}", json={"filters": f})
                    body = (pdf_text if fmt == "pdf" else xlsx_cells)(e.content) if e.status_code == 200 else e.text
                    res[f"{who}/{code}/{i}/{fmt}"] = {"status": e.status_code, "type": e.headers.get("content-type"),
                                                      "name": e.headers.get("content-disposition"), "body": body}  # fmt: skip
    with gzip.open(out, "wt") as fh:
        json.dump(res, fh, sort_keys=True, default=str)
    print(f"dumped {len(res)} FIN entries -> {out}")


def wrapped(f: str) -> str:
    """golden.diff expects every entry to be a dict: wrap the plain ones (matrix, views status)."""
    d = json.load(gzip.open(f, "rt"))
    out = f.replace(".json.gz", ".w.json.gz")
    with gzip.open(out, "wt") as fh:
        json.dump({k: v if isinstance(v, dict) else {"body": v} for k, v in d.items()}, fh, sort_keys=True)
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--base")
    a.add_argument("--db")
    a.add_argument("--out")
    a.add_argument("--diff", nargs=2)
    a.add_argument("--noise")
    x = a.parse_args()
    if x.diff:
        import golden

        sys.exit(golden.diff(wrapped(x.diff[0]), wrapped(x.diff[1]), x.noise))
    scratch_only(x.base, x.db)
    dump(x.base, x.out)
