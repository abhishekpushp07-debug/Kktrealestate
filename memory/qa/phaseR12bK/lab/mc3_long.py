"""R12b-K lab wrapper: tools/lab/mc3_labs.py unchanged, but its lab backend may take up to 40 min to finish start-up
(a version bump on the volume copy re-runs every one-time step). Usage: same arguments as mc3_labs.py."""
import os, runpy, subprocess, sys, time
import httpx
LAB = "/root/r12bkwt/backend/tools/lab"; sys.path[:0] = [LAB, "/root/r12bkwt/backend"]
import mc1_stamp_lab as m  # noqa: E402

def serve(dst):
    log = open(f"{os.environ.get('KKT_LAB_TMP', '/var/lib/kkt_lab')}/mc1lab_{m.PORT}.log", "w")
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(m.PORT)], cwd=m.BACKEND,
                         env=m.env_for(dst), stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(1200):
        try:
            if httpx.get(f"http://127.0.0.1:{m.PORT}/api/health", timeout=2).json().get("startup", {}).get("done"):
                return p
        except Exception:
            pass
        time.sleep(2)
    os.killpg(p.pid, 15); raise SystemExit("lab backend did not start in 40 min")

m.serve = serve
sys.argv = [f"{LAB}/mc3_labs.py"] + sys.argv[1:]
runpy.run_path(f"{LAB}/mc3_labs.py", run_name="__main__")
