"""The production (cloud) build runs with CI=true and no cache, so every ESLint warning in every file is an error.
Reproduce it exactly, into a temp dir so the served preview build is never touched (tools/ci_build_check.sh = same)."""

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

# MEM1: the deploy sets none of these, so the test must not inherit them either (BUILD_PATH is set to a temp dir below)
INHERITED = {"DISABLE_ESLINT_PLUGIN", "ESLINT_NO_DEV_ERRORS", "GENERATE_SOURCEMAP", "INLINE_RUNTIME_CHUNK", "NODE_OPTIONS",
             "PUBLIC_URL", "REACT_APP_BASE_PATH", "BUILD_PATH"}  # fmt: skip
FRONTEND = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "frontend")


def test_ci_true_yarn_build_is_clean():
    shutil.rmtree(os.path.join(FRONTEND, "node_modules", ".cache"), ignore_errors=True)  # the cloud has no cache
    with tempfile.TemporaryDirectory() as out:
        env = {k: v for k, v in os.environ.items() if k not in INHERITED}  # MEM1: build.js applies its own defaults
        env.update(CI="true", BUILD_PATH=out)
        r = subprocess.run(
            ["yarn", "build"], check=False, cwd=FRONTEND, env=env, capture_output=True, text=True, timeout=900
        )
        assert r.returncode == 0, (r.stdout + r.stderr)[-4000:]
        assert os.path.exists(os.path.join(out, "index.html"))
        _assert_deploy_defaults(out, r.stdout)


def _deploy_defaults() -> dict:
    """build.js's own defaults: what the deploy (no frontend/.env, none of these set) builds with."""
    src = Path(FRONTEND, "scripts", "build.js").read_text()
    d = json.loads(re.sub(r"(\w+):", r'"\1":', re.search(r"const defaults = (\{[^}]*\})", src).group(1)))
    d["NODE_OPTIONS"] = re.search(r'process\.env\.NODE_OPTIONS \|\| "([^"]+)"', src).group(1)
    return d


def _assert_deploy_defaults(out: str, stdout: str):
    d = _deploy_defaults()
    assert d["GENERATE_SOURCEMAP"] == "false" and d["INLINE_RUNTIME_CHUNK"] == "false" and d["PUBLIC_URL"] == "/", d
    assert d["NODE_OPTIONS"] == "--max-old-space-size=2048", d
    line = f"[build] PUBLIC_URL={d['PUBLIC_URL']} REACT_APP_BASE_PATH={d['REACT_APP_BASE_PATH']}"
    assert line in stdout, stdout[:2000]
    maps = [f for _, _, fs in os.walk(out) for f in fs if f.endswith(".map")]
    assert not maps, maps[:5]  # GENERATE_SOURCEMAP=false
    html = Path(out, "index.html").read_text()
    assert 'src="/static/js/' in html, html[
        :500
    ]  # PUBLIC_URL=/ (INLINE_RUNTIME_CHUNK leaves no mark in a CRA 5 bundle)
