"""phase-oadoc REQ-1420 on a lab copy: every leaf key of every live owner-app report's `data` (all levels, all pages —
HISTORY 25 pages a level — for a P5 Owner and an Account-only person) → tools/owner_app_figure_keys.json (--write), or
the drift check (no key of this copy missing from the file; a key absent here is only counted) + value sanity (a count is a whole number ≥ 0 and < 10^7, a
money_paise key is a whole number, a percent is ≤ 1000, a key's values agree with its unit).
python tools/lab/oadoc_keys.py --base URL --db DB --out F.json [--write]"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import V1, Lab, app_params, wait

SEG = re.compile(r"^[a-z_][a-z0-9_]*(\[\])?$")


def norm(path: str) -> str:
    return ".".join(s if SEG.match(s) else ("*[]" if s.endswith("[]") else "*") for s in path.split("."))


TIE_NAMES: dict = {}  # report → the tie checks seen (each must have its unit in owner_app_units.TIES)


def walk(x, path, out):
    if isinstance(x, dict):
        if path == "ties[]" and "check" in x:
            TIE_NAMES.setdefault(out.get("_code"), set()).add(x["check"])
        for k, v in x.items():
            if not k.startswith("_") and k != "drill":  # _d / _sort: display and sort helpers; drill: OA-DR tokens
                walk(v, f"{path}.{k}" if path else k, out)
    elif isinstance(x, list):
        for v in x:
            walk(v, path + "[]", out)
    elif path:
        e = out.setdefault(norm(path), {"types": set(), "vals": []})
        e["types"].add("bool" if isinstance(x, bool) else type(x).__name__)
        if isinstance(x, (int, float)) and not isinstance(x, bool) and len(e["vals"]) < 2000:
            e["vals"].append(x)


def collect(L: Lab) -> dict:
    inv: dict = {}
    L.people(("owner", "accounts"))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^dev-oadoc-"}}, {"$set": {"status": "unlinked"}})
    for who in ("owner", "accounts"):
        key = L.link(who, f"dev-oadoc-{who}")
        for r in L.call("GET", V1 + "/catalog", key)[1]["reports"]:
            for lv in r["levels"]:
                cur, n = None, 0
                while n < 25:
                    n += 1
                    f = {"from_date": "2026-10-01", "to_date": "2026-11-30"} if r["code"] == "FIN-2" else {}
                    q = app_params(f, level=lv) + ([("cursor", cur)] if cur else [])
                    while True:
                        st, js, resp = L.call("GET", f"{V1}/reports/{r['id']}", key, params=q)
                        if not wait(resp):
                            break
                    if st != 200:
                        break
                    d = inv.setdefault(r["code"], {})
                    d["_code"] = r["code"]
                    walk(js["data"], "", d)
                    d.pop("_code")
                    cur = js["page"]["next"]
                    if not cur:
                        break
    return inv


def sane(u: str, vals: list) -> bool:
    ints = all(isinstance(v, int) or float(v).is_integer() for v in vals)
    if u == "count":
        return ints and all(0 <= v < 10**7 for v in vals)
    if u == "money_paise":
        return ints
    if u == "percent":
        return all(-1000 <= v <= 1000 for v in vals)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    from tools import owner_app_units as U

    inv = collect(Lab(a.base, a.db))
    found = {c: {p: sorted(e["types"]) for p, e in sorted(d.items())} for c, d in sorted(inv.items())}
    if a.write:  # the union over the copies it ran on: a list that is empty in one copy keeps its keys
        old = U.keys()
        both = {c: {p: sorted(set(t) | set(old.get(c, {}).get(p, []))) for p, t in {**old.get(c, {}), **found.get(c, {})}.items()}
                for c in sorted(set(old) | set(found))}  # fmt: skip
        U.KEYS_FILE.write_text(json.dumps({c: dict(sorted(d.items())) for c, d in both.items()}, indent=1) + "\n")
    have = U.keys()
    R = {"reports": len(found), "keys": sum(map(len, found.values())),
         "new_keys": [(c, p) for c, d in found.items() for p in d if p not in have.get(c, {})],
         "absent_in_this_copy": len([1 for c, d in have.items() for p in d if p not in found.get(c, {})]),
         "insane": [(c, p, U.unit(c, p, found[c][p]), e["vals"][:5]) for c, d in inv.items() for p, e in d.items()
                    if e["vals"] and not sane(U.unit(c, p, found[c][p]), e["vals"])],
         "ties_without_unit": [(c, t) for c, ts in TIE_NAMES.items() for t in ts if t not in U.TIES.get(c, {})],
         "ties_seen": sum(map(len, TIE_NAMES.values())), "per_unit": {}}  # fmt: skip
    for c, d in found.items():
        for p, t in d.items():
            u = U.unit(c, p, t)
            R["per_unit"][u] = R["per_unit"].get(u, 0) + 1
    R["PASS"] = not R["new_keys"] and not R["insane"] and not R["ties_without_unit"]
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps(R, default=str)[:3000])
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
