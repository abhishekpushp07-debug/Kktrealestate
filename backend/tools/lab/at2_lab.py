"""phase AT2 lab (JRN-1101 + REQ-1734) on one fresh BKA3a copy: `/me.rights` equals the website's own list (GET /api/auth/me)
for the Owner, Accounts without P5, a partner and Sales; Accounts' role loses finance.waiver.view on the website and the very
next /me shows it; then app_track_fixture.py --p28 twice (the same ids) and --p28-cleanup (lab only) with every flat
Available again.  python tools/lab/at2_lab.py --base URL --db DB --out OUT"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from bka5a_lab import setup
from oa2_common import V1

WHO = ("owner", "accounts", "partner", "sales")
WV = "finance.waiver.view"


def same(L, who) -> dict:
    st, me, _ = L.call("GET", V1 + "/me", L.key[who])
    web = L.call("GET", "/api/auth/me", L.tok[who])[1]
    return {"status": st, "rights": len(me.get("rights") or []), "equal": me.get("rights") == sorted(web.get("permissions") or []),
            "waiver_view": WV in (me.get("rights") or []), "keys": sorted(me)}  # fmt: skip


def fixture(base, flag) -> dict:
    r = subprocess.run([sys.executable, "tools/app_track_fixture.py", "--base", base, flag], capture_output=True, text=True, check=False,
                       timeout=600)  # fmt: skip
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = setup(a)
    out = {"me": {w: same(L, w) for w in WHO}}
    L.tick("accounts", drop=(WV,))
    out["after_drop"] = same(L, "accounts")
    L.tick("accounts", add=(WV,))
    out["after_restore"] = same(L, "accounts")
    one, two = fixture(a.base, "--p28"), fixture(a.base, "--p28")
    ids = lambda f: {k: v["id"] for k, v in f.items() if k.startswith("zz_app_test_")}
    out["p28"] = {"first": one, "same_ids": ids(one) == ids(two) and len(ids(one)) == 4,
                  "same_target": one["transfer_target_flat"] == two["transfer_target_flat"],
                  "bookings_once": {n: L.db.bookings.count_documents({"customer_id": one[f"zz_app_test_{n}"]["customer_id"],
                                                                      "status": "Active"}) for n in range(4, 8)}}  # fmt: skip
    clean = fixture(a.base, "--p28-cleanup")
    flats = [one[f"zz_app_test_{n}"]["flat_id"] for n in range(4, 8)]
    out["cleanup"] = {"rows": clean, "flats_available": [L.db.flats.find_one({"id": f})["status"] for f in flats],
                      "statuses": [L.db.bookings.find_one({"id": one[f"zz_app_test_{n}"]["id"]})["status"] for n in range(4, 8)]}  # fmt: skip
    m = out["me"]
    out["PASS"] = (all(v["status"] == 200 and v["equal"] and v["keys"] == ["company", "name", "rights", "role"] for v in m.values())
                   and out["after_drop"]["equal"] and not out["after_drop"]["waiver_view"] and out["after_restore"]["waiver_view"]
                   and out["p28"]["same_ids"] and out["p28"]["same_target"] and set(out["p28"]["bookings_once"].values()) == {1}
                   and set(out["cleanup"]["flats_available"]) == {"Available"} and set(out["cleanup"]["statuses"]) == {"Cancelled"})  # fmt: skip
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({"PASS": out["PASS"], "me": m, "after_drop": out["after_drop"], "p28": {k: v for k, v in out["p28"].items() if k != "first"},
                      "cleanup_flats": out["cleanup"]["flats_available"]}))  # fmt: skip
    sys.exit(0 if out["PASS"] else 1)


if __name__ == "__main__":
    main()
