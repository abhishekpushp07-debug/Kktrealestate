"""Iteration 48: an export's worker process never holds up a stop / reload / redeploy of a copy."""

import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import requests

from tools._env import DEMO_PASSWORD

BACKEND = Path(__file__).resolve().parents[1]


def _port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_app_exits_within_10s_after_an_export(role_lock):
    """role_lock: a server start resets system roles (Accounts gets P5 back) — never under an Account-only test."""
    port = _port()
    env = {**os.environ, "STARTUP_TASKS": "off", "KKT_LEADER": "off"}
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=BACKEND, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
    )  # fmt: skip
    try:
        base = f"http://127.0.0.1:{port}/api"
        for _ in range(120):
            try:
                if requests.get(f"{base}/health", timeout=2).status_code < 500:
                    break
            except requests.RequestException:
                time.sleep(0.5)
        login = {"email": "admin@kkt.in", "password": DEMO_PASSWORD}
        h = {
            "Authorization": "Bearer "
            + requests.post(f"{base}/auth/login", json=login, timeout=30).json()["access_token"]
        }
        r = requests.post(
            f"{base}/powerful/fin/FIN-3/export/pdf", json={"filters": {"as_of": "2026-06-30"}}, headers=h, timeout=120
        )
        assert r.status_code == 200 and r.content[:4] == b"%PDF"  # the export pool (a separate process) is now alive
        t = time.monotonic()
        proc.send_signal(signal.SIGTERM)
        proc.wait(timeout=10)
        assert time.monotonic() - t < 10
        left = subprocess.run(
            ["pgrep", "-g", str(proc.pid)], capture_output=True, text=True, check=False
        ).stdout.split()
        assert not left, f"processes left in the app's group: {left}"
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
