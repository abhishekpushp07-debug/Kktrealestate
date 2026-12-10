"""phase-oa3a lab (scratch copy only): JRN-781…783 checks for the 5 new owner-app reports that the tie-out does not cover.
P5 scan as a non-P5 person (CASH-DAY: 403 like the website), a missing website permission (403 + not in the catalog), cache
across persons, another company (404, no foreign ids). python tools/lab/oa3a_lab.py --base URL --db DB --out F.json"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import V1, Lab, app_params
from oa2_lab import requests_token
from oa2_tieout import FLAT_WORDS, P5_WORD, scan
from oa3a_tieout import website

NEW = ["CUS-1", "SAL-1", "UNI-BOOK", "CASH-DAY", "HISTORY"]
STRICT = ("UNI-BOOK", "CASH-DAY")  # the website has no Account-only view of these: the app needs P5_PERM too
R = {"checks": []}


def check(name, ok, info=""):
    R["checks"].append({"name": name, "ok": bool(ok), "info": info})
    print("PASS" if ok else "FAIL", name, "" if ok else str(info)[:600], flush=True)


def gate_perms(code: str, perms: set) -> set:
    """The role permissions that open this report on the website (dropping them all closes it)."""
    from services.report_access import canonical, gate

    if code == "CASH-DAY":
        return {"finance.roznamcha.view"} & perms
    if code == "HISTORY":
        return {"admin.history.view"} & perms
    shared, own = gate("universal" if code == "UNI-BOOK" else code)
    return {p for p in perms if p == own or canonical(p) in shared}


def levels(cat, rid):
    return next(r["levels"] for r in cat["reports"] if r["id"] == rid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # before any app import (Lab binds it too)
    L = Lab(a.base, a.db)
    L.people()
    db, home = L.db, L.home
    FLAT_WORDS.update(
        f["flat_number"] for f in db.flats.find({"company_id": home}, {"flat_number": 1})
        if P5_WORD.fullmatch(f["flat_number"] or "")
    )  # fmt: skip
    okey, akey = L.link("owner", "dev-oa3a-lab-owner"), L.link("accounts", "dev-oa3a-lab-accounts")
    ocat, acat = (L.call("GET", V1 + "/catalog", k)[1] for k in (okey, akey))
    live = [r["code"] for r in ocat["reports"]]
    check("JRN-781 catalog (owner): the 5 new reports are listed", all(c in live for c in NEW), live)

    # P5 scan as the non-P5 person, every level, default filters; CASH-DAY follows the website (403 for no P5)
    hits, st_eq, n = scan(acat), [], 0
    for code in NEW:
        ws, _ = website(L, "accounts", code, {})
        in_cat = code in [r["code"] for r in acat["reports"]]
        lvls = levels(acat, code.lower()) if in_cat else ["company"]
        for lv in lvls:
            s, js, _ = L.app(akey, code.lower(), app_params({}, level=lv))
            n += 1
            st_eq.append((code, lv, ws, s, in_cat))
            if s == 200:
                hits += [(code, lv, h) for h in scan(js)]
    cash = [x for x in st_eq if x[0] == "CASH-DAY"]
    R["p5_scan"] = {"answers": n, "hits": hits[:20]}
    check("REQ-1157 non-P5 person: 0 P5 keys/labels/words in the catalog and every level of the 5 reports",
          acat["person"]["p5"] is False and not hits and n >= 5, hits[:5])  # fmt: skip
    check("CASH-DAY for the non-P5 person: app 403 + not in the catalog (stricter than the website, root-accepted)",
          bool(cash) and all(s == 403 and not c for _, _, w, s, c in cash), cash)  # fmt: skip
    check("the others: app status = website status for the non-P5 person (UNI-BOOK/CASH-DAY: app 403, stricter)",
          all(w == s for c, _, w, s, _ in st_eq if c not in STRICT), st_eq)  # fmt: skip

    # a missing website permission → 403 NOT_ALLOWED and gone from the catalog (partner's role, put back after)
    role = db.roles.find_one({"id": L.user("partner")["role_id"]})
    perms, res = set(role["permissions"]), []
    pkey = L.link("partner", "dev-oa3a-lab-partner")
    for code in NEW:
        drop = gate_perms(code, perms)
        if not drop:
            res.append((code, "partner cannot open it already", L.app(pkey, code.lower())[0]))
            continue
        L.tick("partner", drop=drop)
        s, js, _ = L.app(pkey, code.lower())
        cat = L.call("GET", V1 + "/catalog", pkey)[1]
        L.tick("partner", add=drop)
        s2 = L.app(pkey, code.lower())[0]
        res.append((code, s, js.get("code"), code in [r["code"] for r in cat["reports"]], s2))
    R["permission"] = res
    check("a missing website permission → 403 NOT_ALLOWED, absent from the catalog; back → 200",
          all(len(x) == 5 and x[1] == 403 and x[2] == "NOT_ALLOWED" and not x[3] and x[4] == 200 for x in res if len(x) == 5)
          and all(x[2] == 403 for x in res if len(x) == 3), res)  # fmt: skip

    # cache across persons: owner first, then the non-P5 person, same filters → each gets their own website answer
    cross = []
    for code in [c for c in NEW if c != "CASH-DAY"]:
        so, jo, _ = L.app(okey, code.lower())
        sa, ja, _ = L.app(akey, code.lower())
        if sa != 200:
            cross.append((code, so, sa))
            continue
        cross.append(
            (
                code,
                jo["data"].get("account_only"),
                ja["data"].get("account_only"),
                jo["generated_at"] != ja["generated_at"] or code in ("UNI-BOOK", "HISTORY"),
            )
        )
    R["cache_cross_person"] = cross
    check("cache never crosses persons: the non-P5 person right after the owner gets an account-only answer, not the owner's",
          all(len(x) == 3 or (x[2] in (True, None) and x[3]) for x in cross), cross)  # fmt: skip

    # another company: its session → 404 on every new report; no other-company id in any owner page
    tt = requests_token(L, "TS7101", "9876571001", "582913")
    other = [L.call("GET", f"{V1}/reports/{c.lower()}", tt)[0] for c in NEW]
    foreign = {p["id"] for p in db.projects.find({"company_id": {"$ne": home}}, {"id": 1})}
    foreign |= {c["id"] for c in db.customers.find({"company_id": {"$ne": home}}, {"id": 1}).limit(5000)}
    leaks = []
    for code in NEW:
        for lv in levels(ocat, code.lower()):
            s, js, r = L.app(okey, code.lower(), app_params({}, level=lv))
            leaks += [(code, lv, x) for x in foreign if x in r.text][:3]
    R["isolation"] = {"other_company_status": other, "leaks": leaks}
    check("another company: 404 on all 5; no other-company project/customer id in any owner answer",
          other == [404] * 5 and not leaks, R["isolation"])  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    bad = [c["name"] for c in R["checks"] if not c["ok"]]
    print("FAILED:", bad or "none")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
