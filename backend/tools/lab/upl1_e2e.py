"""UPL1 end to end (copy only): a 4 MB KYC file through the owner-app route — POST …/kyc/uploads → PUT part 1 (4 MB,
with a Content-Length, as the app sends it) → POST …/complete; the stored object's sha256 = the file's.
python tools/lab/upl1_e2e.py --base URL --db DB --out F"""

import argparse
import hashlib
import json
import os
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka5a_lab import setup

S = "/api/owner-app/v1/sales"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only
    L = setup(a)
    key = L.key["owner"]
    pdf = b"%PDF-1.4\n%" + os.urandom(4 * 1024 * 1024 - 10)
    sha = hashlib.sha256(pdf).hexdigest()
    st, c, _ = L.web("/customers", "owner", {"full_name": "Upl One", "phone": f"9{uuid.uuid4().int % 10**9:09d}",
                                             "co_applicants": [{"name": "Upl Co", "relation": "Spouse"}]})  # fmt: skip
    co = L.db.customers.find_one({"id": c["id"]})["co_applicants"][0]["id"]

    def app(m, path, body=None, raw=None, extra=None):
        h = {"Authorization": "Bearer " + key, "Idempotency-Key": uuid.uuid4().hex, **(extra or {})}
        r = L.s.request(m, L.B + S + path, json=body, data=raw, headers=h, timeout=300)
        return r.status_code, (r.json() if r.content else {})

    meta = {"co_applicant_id": co, "kind": "kyc_pan", "filename": "pan.pdf", "size": len(pdf)}
    s1, up = app("POST", f"/customers/{c['id']}/kyc/uploads", meta)
    s2, part = app("PUT", f"/customers/{c['id']}/kyc/uploads/{up['id']}/parts/1", raw=pdf,
                   extra={"X-Part-Sha256": sha, "Content-Type": "application/octet-stream"})  # fmt: skip
    s3, f = app("POST", f"/customers/{c['id']}/kyc/uploads/{up['id']}/complete")
    stored = L.db.files.find_one({"id": f.get("id")}, {"_id": 0, "sha256": 1, "size": 1, "storage_key": 1}) or {}
    # the stored object itself, read back the website's way: GET /api/files/{id}/url (a signed link) -> download
    _su, link, _ = L.call("GET", f"/api/files/{f.get('id')}/url", L.tok["owner"])
    r = L.s.get(L.B + link["url"] if link["url"].startswith("/") else link["url"], timeout=300, allow_redirects=True)
    got = hashlib.sha256(r.content).hexdigest() if r.status_code == 200 else f"HTTP {r.status_code}"
    out = {"size": len(pdf), "part_size": up.get("part_size"), "statuses": [st, s1, s2, s3], "part": part,
           "file_sha256": sha, "record_sha256": stored.get("sha256"), "object_sha256": got, "record_size": stored.get("size")}  # fmt: skip
    out["PASS"] = [s1, s2, s3] == [201, 200, 201] and stored.get("sha256") == sha and got == sha
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    main()
