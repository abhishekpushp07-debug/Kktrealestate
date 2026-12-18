"""OA0 (REQ-1074, JRN-592): one sample answer per owner-app report, taken from real data on a lab copy of the preview
(never the preview itself).
- Every real person's name is masked wherever it appears (names are read from the copy); e-mails and phones are masked
  by shape; PAN, Aadhaar and addresses are masked by key.
- Every list is cut to 3 rows.
Writes docs/owner-app/samples.json; then run python -m tools.owner_app_docs --write.
python tools/lab/owner_app_samples.py --base http://127.0.0.1:8047 --db kkt_wt_src --who admin@kkt.in:PASSWORD"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
PERSON = re.compile(r"(^|_)(customers_names|person|people_names|owner|rm|sales_person|sales_name|by|received_by_name|actor|who|"
                    r"user_name|phone|mobile|email|address|pan|aadhaar|father|spouse|co_applicant|nominee|contact|caller|staff|"
                    r"broker_name|title_name)$")  # fmt: skip
KEEP = re.compile(r"(^|_)(project|tower|block|section|mode|bank|stage|type|band|source|status|kind|module)(_name)?$")
ROWS = 3


class Mask:
    def __init__(self, names: set[str]):
        self.seen: dict[str, str] = {}
        ns = sorted((n for n in names if n and len(n) >= 3), key=len, reverse=True)
        self.rx = re.compile("|".join(re.escape(n) for n in ns)) if ns else None

    def text(self, v: str) -> str:
        v = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "person@example.invalid", v)
        v = re.sub(r"\b(\+?91[ -]?)?[6-9]\d{9}\b", "98XXXXXXXX", v)
        if self.rx:
            v = self.rx.sub(
                lambda m: self.seen.setdefault(m.group(0), f"Person {len(self.seen) + 1}"),
                v,
            )
        return v

    def word(self, key: str, v: str) -> str:
        if not v or not v.strip():
            return v
        if re.search(r"phone|mobile", key):
            return "98XXXXXX" + v[-2:] if len(v) >= 4 else "98XXXXXXXX"
        if "email" in key:
            return "person@example.invalid"
        if re.search(r"pan|aadhaar", key):
            return "XXXXXXXX"
        if "address" in key:
            return "Masked address, Patna"
        return (
            self.text(v) if self.rx and self.rx.search(v) else self.seen.setdefault(v, f"Person {len(self.seen) + 1}")
        )

    def __call__(self, x, key=""):
        if isinstance(x, dict):
            return {k: self(v, k) for k, v in x.items()}
        if isinstance(x, list):
            return [self(v, key) for v in x[:ROWS]]
        if isinstance(x, str) and PERSON.search(key.lower()) and not KEEP.search(key.lower()):
            return self.word(key.lower(), x)
        return self.text(x) if isinstance(x, str) else x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument(
        "--db",
        required=True,
        help="the lab copy behind --base (read-only: the names to mask)",
    )
    ap.add_argument(
        "--who",
        required=True,
        help="email:password of a KKT Super Admin on the lab copy",
    )
    ap.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parents[3] / "docs" / "owner-app" / "samples.json"),
    )
    a = ap.parse_args()
    assert ":8001" not in a.base and "preview.emergentagent" not in a.base, "lab copies only, never the preview"
    from pymongo import MongoClient

    from tools._env import bind_db

    bind_db(a.db)
    from tools.owner_app_docs import registry

    ro = MongoClient(os.environ["MONGO_URL"])[a.db]
    names = set()
    for coll, fields in (("customers", ("full_name", "father_name", "spouse_name")), ("leads", ("name",)), ("users", ("name",)),
                         ("brokers", ("name",)), ("bookings", ("customer_name",))):  # fmt: skip
        for d in ro[coll].find({}, {f: 1 for f in fields}):
            names |= {d.get(f) for f in fields if isinstance(d.get(f), str)}
    email, pw = a.who.split(":", 1)
    c = httpx.Client(
        base_url=a.base.rstrip("/"),
        timeout=180,
        headers={"X-Rate-Limit-Bypass": "kkt-test-bypass-local"},
    )
    tok = c.post("/api/auth/login", json={"email": email, "password": pw}).json()
    c.headers["Authorization"] = "Bearer " + (tok.get("access_token") or tok["token"])
    as_of = c.get("/api/health").json().get("business_day") or None
    out = {}
    for r in registry():
        _, path = r["engine"].split(" ", 1)
        if r["id"] == "CASH-DAY":
            res = c.get(path, params={"date_from": "2026-11-01", "date_to": "2026-11-30"})
        elif r["id"] == "HISTORY":
            res = c.get(path, params={"limit": 3})
        elif r["id"] == "UNI-BOOK":
            res = c.post(path, json={"filters": {}, "preset": "company"})
        else:
            res = c.post(path, json={"filters": {"as_of": as_of} if as_of else {}})
        res.raise_for_status()
        raw = res.json()
        data = Mask(names)(raw)
        ties = raw.get("ties") if isinstance(raw, dict) else None
        out[r["id"]] = {
            "id": r["id"].lower(), "name": r["name"], "as_of": raw.get("as_of") or raw.get("date_to"),
            "matches_website": {"ok": bool(raw.get("ties_ok", True)),
                                "checks": [{"name": t.get("name") or t.get("label") or t.get("check"), "ok": bool(t.get("ok", True))}
                                           for t in (ties or [])[:ROWS] if isinstance(t, dict)]},
            "page": {"size": ROWS, "next": None}, "cache": {"age_s": 0, "max_age_s": 180},
            "note": f"a real answer from a lab copy of the preview: names, phones and e-mails masked, every list cut to {ROWS} rows",
            "data": data,
        }  # fmt: skip
        print(r["id"], res.status_code, len(json.dumps(data)) // 1024, "KB")
    Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
