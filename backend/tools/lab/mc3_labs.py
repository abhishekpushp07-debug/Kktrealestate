"""MC3 Q-204/205/206: the isolation proof on a lab copy (volume copy by default) with two lab companies built through
the API. Restore → stamp (as a deploy would) → this build serves it → seed A, B → tools/isolation_proof.py → drop.
python tools/lab/mc3_labs.py --src /root/kkt_db_backups/kkt_volume.archive.gz:kkt_volume --dst kkt_mc3_vol --out F"""

import argparse
import json
import os
import subprocess
import sys

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
sys.path.insert(0, BACKEND)
from mc1_stamp_lab import PORT, env_for, restore, serve, stamp_proc  # noqa: E402
from pymongo import MongoClient  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert a.dst not in ("test_database", os.environ.get("DB_NAME")), "lab copies only"  # before bind_db sets DB_NAME
    from tools._env import bind_db

    bind_db(a.dst)
    from tools import fake_storage, fake_supabase

    fake_storage.use_fake()  # the proof uploads its own files: the local fakes, never real storage
    fake_supabase.use_fake()
    restore(a.src, a.dst)
    st = stamp_proc(a.dst, None)
    base = f"http://127.0.0.1:{PORT}"
    env = {**env_for(a.dst), "TEST_PASSWORD": os.environ.get("DEMO_PASSWORD", ""), "COMPANY_SIGNUP_ENABLED": "preview"}
    p = serve(a.dst)
    rep = {"src": a.src, "stamp": st.get("state"), "seed": []}
    try:
        specs = []
        for name, digits, phone in (("tscheck Lab A", "7531", "9876575311"), ("tscheck Lab B", "7642", "9876576422")):
            r = subprocess.run([sys.executable, "tools/lab/mc3_seed.py", "--base", base, "--db", a.dst, "--name", name,
                                "--digits", digits, "--phone", phone], cwd=BACKEND, env=env, capture_output=True,
                               text=True, timeout=1200)  # fmt: skip
            if r.returncode:
                raise SystemExit(r.stderr[-3000:])
            s = json.loads(r.stdout)
            rep["seed"].append({"code": s["code"], "counts": s["counts"], "errors": len(s["errors"])})
            specs.append((s, f"{s['code']}:{phone}:{s['owner']['pin']}"))
        stf = specs[0][0]["staff"][0]
        r = subprocess.run([sys.executable, "tools/isolation_proof.py", "--base", base, "--db", a.dst, "--a", specs[0][1],
                            "--b", specs[1][1], "--staff", f"{specs[0][0]['code']}:{stf['phone']}:{stf['pin']}",
                            "--out", a.out], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=5400)  # fmt: skip
        rep["proof_stdout"] = r.stdout[-4000:]
        rep["proof_stderr"] = r.stderr[-2000:]
    finally:
        os.killpg(p.pid, 15)
        p.wait(30)
    proof = json.load(open(a.out + ".json")) if os.path.exists(a.out + ".json") else {}
    rep["PASS"] = bool(proof.get("PASS"))
    json.dump(rep, open(a.out + "_lab.json", "w"), indent=1, default=str)
    print(json.dumps(rep, default=str)[:5000])
    MongoClient(os.environ["MONGO_URL"]).drop_database(a.dst)


if __name__ == "__main__":
    main()
