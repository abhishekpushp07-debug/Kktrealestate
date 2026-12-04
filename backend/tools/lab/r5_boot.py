"""Release-5 boot check on a live-like Release-4 copy (a lab copy, never the preview):
the Release-4 build serves the copy (KKT's screens recorded) → this build boots on it as production would (production
host, the shipped .env so company sign-up is OFF, stamping ON): verified backup → background stamping → 0 company-less
rows → enforce → runtime sweep green → KKT's screens read the same as under Release-4 → create-company unreachable.
python tools/lab/r5_boot.py --src kkt_r5_src --base-tree /tmp/wt_phase-release-4 --out F.json"""

import argparse
import json
import os
import re
import subprocess
import sys
import time

import httpx
from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
from mc1_stamp_lab import checksum, env_for, missing, restore  # noqa: E402
from mc1d_identity import diff, snap  # noqa: E402
from r3_speed_ab import BYPASS, login  # noqa: E402

PORT = 8073
LOG = os.path.join(os.environ.get("KKT_LAB_TMP", "/var/lib/kkt_lab"), f"r5boot_{PORT}.log")  # never /tmp
DST = "kkt_r5_boot"
PROD_HOST = "https://erp.kkt-release5-check.example"


DM = re.compile(r"(DM-\d{4}-\d+)")


def tied(db, leaf: str) -> bool:
    """A differing leaf that only swaps one demand for another with the same due date on the same booking (tied rows)."""
    nums = DM.findall(leaf)
    if len(nums) != 2:
        return False
    rows = [db.demands.find_one({"demand_number": n}, {"_id": 0, "due_date": 1, "booking_id": 1}) for n in nums]
    return all(rows) and rows[0]["due_date"] == rows[1]["due_date"] and rows[0]["booking_id"] == rows[1]["booking_id"]


def serve(tree, env):
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(PORT)],
                         cwd=tree, env=env, stdout=open(LOG, "a"), stderr=subprocess.STDOUT,
                         start_new_session=True)  # fmt: skip
    for _ in range(900):
        try:
            if httpx.get(f"http://127.0.0.1:{PORT}/api/health", timeout=2).json().get("startup", {}).get("done"):
                return p
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    raise SystemExit("lab backend did not start")


def stop(p):
    os.killpg(p.pid, 15)
    p.wait(60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--base-tree", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cli = MongoClient(os.environ["MONGO_URL"])
    restore(a.src, DST)
    db = cli[DST]
    # live has run its first-launch reset (no demo marker); the preview backup still carries it → as live
    rep_marker = db.demo_marker.delete_many({}).deleted_count
    base = f"http://127.0.0.1:{PORT}"
    rep = {"src": a.src, "demo_marker_removed": rep_marker, "company_less_before": sum(missing(db).values())}
    # 1. live today: the Release-4 build on this copy
    p = serve(os.path.join(a.base_tree, "backend"), {**env_for(DST), "MC1_STAMP": "off"})
    try:
        h = login(base)
        snap(base, h)
        time.sleep(20)
        r4, r4b = snap(base, h), snap(base, h)
    finally:
        stop(p)
    rep["r4_moves_on_its_own"] = diff(r4, r4b)
    q_before = checksum(DST)
    # 2. this build, booted as production would
    env = {**env_for(DST), "ERP_PUBLIC_URL": PROD_HOST, "COMPANY_SIGNUP_ENABLED": "preview", "MC1_SWEEP_S": "5"}
    env.pop("MC1_STAMP")
    env["MC1_STAMP_BACKUP"] = "local"
    t0 = time.time()
    p = serve(BACKEND, env)
    try:
        rep["boot_s"] = round(time.time() - t0, 1)
        st = {}
        for _ in range(600):  # stamping runs in the background after start-up
            st = (db.platform_settings.find_one({"key": "mc1_stamp"}) or {}).get("value") or {}
            if st.get("state") in ("done", "failed", "partial"):
                break
            time.sleep(2)
        rep["stamp"] = {k: st.get(k) for k in ("state", "stamped", "failed", "backup", "cutover")}
        rep["stamp_s"] = round(time.time() - t0, 1)
        rep["company_less_after"] = missing(db)
        h = login(base)
        sw = {}
        for _ in range(45):  # the sweep runs every MC1_SWEEP_S on the leader once stamping is done
            sw = (db.platform_settings.find_one({"key": "mc1_sweep"}) or {}).get("value") or {}
            if (sw.get("runs") or 0) >= 2:
                break
            time.sleep(2)
        sc = httpx.get(f"{base}/api/admin/scope", headers=h, timeout=60).json()
        modes = sc.get("modes") or {}
        rep["enforced"] = sum(m == "enforce" for m in modes.values())
        rep["observe"] = sorted(c for c, m in modes.items() if m != "enforce")
        rep["sweep"] = {k: sw.get(k) for k in ("state", "runs", "found", "at")}
        snap(base, h)
        time.sleep(20)
        r5 = snap(base, h)
        d = {
            k: [x for x in v if "last_login_at" not in x]
            for k, v in diff(r4, r5).items()
            if k not in rep["r4_moves_on_its_own"]
        }
        rep["kkt_diff_vs_release4"], rep["kkt_tied_order_only"] = {}, {}
        for k, v in d.items():
            real = [x for x in v if not tied(db, x)]
            (rep["kkt_diff_vs_release4"] if real else rep["kkt_tied_order_only"]).__setitem__(
                k, real or v
            ) if v else None
        rep["kkt_surfaces"] = len(r5)
        rep["kkt_non_200"] = {k: v[0] for k, v in r5.items() if v[0] != 200}
        hb = {"X-Rate-Limit-Bypass": BYPASS}
        rep["signup_meta"] = httpx.get(f"{base}/api/signup/meta", headers=hb).json()
        rep["signup_unreachable"] = {
            "code": httpx.get(f"{base}/api/signup/code?code=TS1234", headers=hb).status_code,
            "start": httpx.post(f"{base}/api/signup/start", headers=hb, json={"company_name": "x", "email": "a@kkt-test.invalid"}).status_code,
            "verify": httpx.post(f"{base}/api/signup/verify", headers=hb, json={"token": "x", "code": "123456"}).status_code,
        }  # fmt: skip
        rep["companies"] = db.companies.count_documents({})
        rep["refused"] = db.scope_observations.count_documents({"kind": "refused"})
    finally:
        stop(p)
    rep["q96_identical"] = q_before == checksum(DST)
    ok_signup = rep["signup_meta"].get("enabled") is False and all(v == 404 for v in rep["signup_unreachable"].values())
    rep["PASS"] = bool(rep["stamp"].get("state") == "done" and (rep["stamp"].get("backup") or {}).get("verified")
                       and not rep["company_less_after"] and not rep["observe"]
                       and rep["sweep"].get("state") == "ok" and (rep["sweep"].get("runs") or 0) >= 1 and not rep["kkt_diff_vs_release4"]
                       and ok_signup and rep["companies"] == 1)  # fmt: skip
    json.dump(rep, open(a.out, "w"), indent=1, default=str)
    print(json.dumps(rep, default=str)[:4000])
    if rep["PASS"]:
        cli.drop_database(DST)  # kept on a failure, to look at


if __name__ == "__main__":
    main()
