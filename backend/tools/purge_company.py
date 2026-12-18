"""MC2: remove a tscheck test company — archive first, then delete every row it owns.
Refuses the home company and anything not created as a tscheck company (sink email + name starting "tscheck").
Usage: python tools/purge_company.py --code TS4821 [--yes]   (without --yes: dry run, counts only)"""

import argparse
import gzip
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv  # noqa: E402
from pymongo import MongoClient  # noqa: E402

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
ARCHIVE = Path(__file__).resolve().parents[2] / "memory" / "qa" / "phaseMC2" / "purged"
EXTRA = ("signup_requests", "owner_reset_tokens")


def refuse(msg: str) -> None:
    print(f"REFUSED: {msg}")
    sys.exit(2)


def check(db, c: dict) -> None:
    home = (db.platform_settings.find_one({"key": "home_company_id"}) or {}).get("value")
    if c["id"] == home or not c.get("created_via"):
        refuse("the home company / a company not created by sign-up is never purged")
    if not (c.get("is_tscheck") and (c.get("name") or "").lower().startswith("tscheck")):
        refuse("only tscheck test companies (name 'tscheck…' + @kkt-test.invalid Owner) can be purged")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True)
    ap.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    c = db.companies.find_one({"company_code": a.code.strip().upper()}, {"_id": 0})
    if not c:
        refuse(f"no company with code {a.code}")
    check(db, c)
    cid = c["id"]
    counts = {}
    for name in db.list_collection_names():
        if name == "companies":
            continue
        n = db[name].count_documents({"company_id": cid})
        if n:
            counts[name] = n
    print(json.dumps({"company": c["name"], "code": c["company_code"], "rows": counts}, indent=1))
    if not a.yes:
        print("dry run — add --yes to archive and delete")
        return
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    out = ARCHIVE / f"{c['company_code']}_{datetime.now(timezone.utc):%Y%m%dT%H%M%S}.json.gz"
    with gzip.open(out, "wt") as f:
        dump = {"company": c, **{k: list(db[k].find({"company_id": cid}, {"_id": 0})) for k in counts}}
        json.dump(dump, f, default=str)
    total = sum(len(v) for k, v in dump.items() if k != "company")
    if total != sum(counts.values()):
        refuse("archive count mismatch — nothing deleted")
    for k in counts:
        db[k].delete_many({"company_id": cid})
    for k in EXTRA:
        db[k].delete_many({"company_id": cid})
    db.companies.delete_one({"id": cid})
    db.platform_log.insert_one({"action": "company.purge", "company_id": cid, "actor": "tools/purge_company.py",
                                "detail": {"company": c["name"], "code": c["company_code"], "archive": out.name,
                                           "rows": total}, "at": datetime.now(timezone.utc).isoformat()})  # fmt: skip
    print(f"archived {total} rows → {out}; purged")


if __name__ == "__main__":
    main()
