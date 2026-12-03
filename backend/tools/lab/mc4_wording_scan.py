"""MC4 wording scan (REQ-1061, Q-208): signed in as a Standard English company, read every OpenAPI GET route (ids filled
from that company's own rows), every PDF and Excel it returns, and count forbidden words (P5, Roznamcha, Counter, KKT,
Devanagari outside the Hindi message templates). Stored codes (ids, keys, codes, stored values) are listed apart —
they never change (REQ-1060) and are not shown as words.

python tools/lab/mc4_wording_scan.py --base http://localhost:8031 --who TS7101:9876571001:582913 --out /tmp/scan.json"""

import argparse
import io
import json
import os
import re
import sys
from pathlib import Path

import httpx
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from services.wording import CODE_KEY  # noqa: E402
from tools.isolation_proof import PARAM, excluded, fill, samples, sign_in  # noqa: E402

FORBIDDEN = re.compile(r"\bP5\b|\bp5\b|\bRoznamcha\b|\bCounter\b|\bKKT\b|[\u0900-\u097F]+")
HINDI_OK = ("hindi", "_hi", ".hi.", ".hi", "lang", "language", "hi_")


def words_in(obj, key="", out=None, path=""):
    """(shown, stored) forbidden-word hits in a JSON tree; stored = under a code-like key (never shown as words)."""
    out = out if out is not None else ([], [])
    if isinstance(obj, dict):
        for k, v in obj.items():
            words_in(v, k, out, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:400]):
            words_in(v, key, out, f"{path}[{i}]")
    elif isinstance(obj, str):
        for m in FORBIDDEN.finditer(obj):
            if m.group(0)[0] >= "\u0900" and any(h in path.lower() for h in HINDI_OK):
                continue
            stored = bool(CODE_KEY.search(key.lower()))
            out[1 if stored else 0].append({"at": path, "word": m.group(0), "text": obj[:120]})
    return out


def doc_text(ct, body):
    if "pdf" in ct:
        from pypdf import PdfReader

        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(body)).pages)
    if "spreadsheet" in ct or "excel" in ct:
        from openpyxl import load_workbook

        wb = load_workbook(io.BytesIO(body), read_only=True)
        return "\n".join(
            [ws.title for ws in wb.worksheets]
            + [str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row if isinstance(c, str)]
        )
    if "csv" in ct or "text/plain" in ct or "html" in ct:
        return body.decode(errors="replace")
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8001")
    ap.add_argument("--who", required=True, help="CODE:phone:pin of a Standard English company's owner")
    ap.add_argument("--db", default=os.environ.get("DB_NAME"))
    ap.add_argument("--extra", default="", help="file with more GET paths (one per line), e.g. export downloads")
    ap.add_argument("--out", required=True)
    x = ap.parse_args()
    db = MongoClient(os.environ["MONGO_URL"])[x.db]
    base = x.base.rstrip("/")
    me = sign_in(base, db, x.who)
    smp = samples(db, me.cid)
    spec = httpx.get(f"{base}/api/openapi.json", timeout=60).json()
    paths = [p for p, ops in spec["paths"].items() if "get" in ops and not excluded(p)]
    paths += [ln.strip() for ln in (Path(x.extra).read_text().splitlines() if x.extra else []) if ln.strip()]
    rep = {"who": x.who, "routes": 0, "docs": 0, "shown": [], "stored": 0, "errors": []}
    with httpx.Client(base_url=base, headers=me.h, timeout=120) as c:
        for p in paths:
            url = fill(p, smp) if PARAM.search(p) else p
            try:
                r = c.get(url)
            except httpx.HTTPError as e:
                rep["errors"].append({"url": url, "error": str(e)[:120]})
                continue
            rep["routes"] += 1
            if r.status_code in (502, 503) and "STORAGE" in r.text:
                rep.setdefault("storage_offline", []).append(url)  # scratch copies have no object store
            elif r.status_code >= 500:
                rep["errors"].append({"url": url, "status": r.status_code})
            ct = r.headers.get("content-type", "")
            if "json" in ct:
                try:
                    shown, stored = words_in(r.json())
                except ValueError:
                    continue
                rep["stored"] += len(stored)
                rep.setdefault("stored_list", []).extend({"url": url, **h} for h in stored[:3])
                rep["shown"] += [{"url": url, **h} for h in shown[:5]]
            elif r.status_code == 200 and not re.search(r"/(documents|files|photos|kyc)/", url):  # not uploads
                try:
                    text = doc_text(ct, r.content)
                except Exception as e:  # noqa: BLE001 — a broken document is a finding, not a crash
                    rep["errors"].append({"url": url, "doc": ct, "error": str(e)[:120]})
                    continue
                rep["docs"] += 1 if text else 0
                for m in list(FORBIDDEN.finditer(text))[:5]:
                    rep["shown"].append({"url": url, "doc": ct.split(";")[0], "word": m.group(0),
                                         "text": text[max(0, m.start() - 50) : m.end() + 50]})  # fmt: skip
    rep["forbidden_shown"] = len(rep["shown"])
    Path(x.out).write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(f"routes {rep['routes']} · docs {rep['docs']} · forbidden shown {rep['forbidden_shown']} · "
          f"stored codes {rep['stored']} · 5xx/errors {len(rep['errors'])}")  # fmt: skip
    return 0 if not rep["shown"] and not rep["errors"] else 1


if __name__ == "__main__":
    sys.exit(main())
