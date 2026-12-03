"""2026-12-02 incident guard: a lab tool with a target database binds every in-process app module to it (or refuses)."""

import os
import re
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
APP_IMPORT = re.compile(r"^\s*(from|import) (db|services|routers|core|utils|deps|server|supa|storage|seed\w*)\b", re.M)
TARGET_ARG = re.compile(r'add_argument\("--(db|dst)"')


def _py(code: str, db: str):
    env = {**os.environ, "DB_NAME": db}
    return subprocess.run(
        [sys.executable, "-c", code], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=60
    )


def test_refuses_when_db_module_points_elsewhere():
    r = _py("import db; from tools._env import bind_db; bind_db('kkt_guard_target')", "kkt_guard_other")
    assert r.returncode != 0 and "REFUSED: app modules are bound to 'kkt_guard_other'" in r.stderr + r.stdout


def test_binds_before_app_modules_load():
    r = _py(
        "from tools._env import bind_db; bind_db('kkt_guard_target'); import db; print(db.db.name)", "kkt_guard_other"
    )
    assert r.returncode == 0 and r.stdout.strip().splitlines()[-1] == "kkt_guard_target", r.stderr


def test_every_lab_tool_with_a_target_db_binds_it():
    missing = []
    for f in sorted([*BACKEND.glob("tools/*.py"), *BACKEND.glob("tools/lab/*.py")]):
        s = f.read_text()
        if TARGET_ARG.search(s) and APP_IMPORT.search(s) and "bind_db(" not in s:
            missing.append(str(f.relative_to(BACKEND)))
    assert missing == []
