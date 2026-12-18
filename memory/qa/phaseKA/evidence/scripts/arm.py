"""KA lab wrapper: python arm.py TOOL.py ARGS... Runs a lab tool; every `sys.executable -m uvicorn` subprocess it starts uses the ka
venv (uvicorn 0.27.1) when its cwd is under KA_TREE, else the preview's /root/.venv (uvicorn 0.25.0, read-only use)."""

import os
import runpy
import subprocess
import sys

KA_TREE = os.path.realpath(os.environ.get("KA_TREE", "/root/kawt"))
KA_PY = os.environ.get("KA_PY", "/var/lib/kkt_lab/ka_venv/bin/python")
BASE_PY = "/root/.venv/bin/python"
_Popen = subprocess.Popen


class Popen(_Popen):
    def __init__(self, args, *a, **kw):
        if isinstance(args, list) and args[:1] == [sys.executable] and "uvicorn" in args:
            cwd = os.path.realpath(str(kw.get("cwd") or os.getcwd()))
            py = KA_PY if cwd.startswith(KA_TREE) else BASE_PY
            args = [py, *args[1:]]
            ver = subprocess.run([py, "-c", "import uvicorn;print(uvicorn.__version__)"], capture_output=True, text=True).stdout.strip()
            print(f"[arm] {cwd} -> {py} (uvicorn {ver})", file=sys.stderr, flush=True)
        super().__init__(args, *a, **kw)


subprocess.Popen = Popen
sys.argv = sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
runpy.run_path(sys.argv[0], run_name="__main__")
