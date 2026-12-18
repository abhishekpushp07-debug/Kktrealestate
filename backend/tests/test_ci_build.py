"""The production (cloud) build runs with CI=true and no cache, so every ESLint warning in every file is an error.
Reproduce it exactly, into a temp dir so the served preview build is never touched (tools/ci_build_check.sh = same)."""

import os
import shutil
import subprocess
import tempfile

FRONTEND = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "frontend")


def test_ci_true_yarn_build_is_clean():
    shutil.rmtree(os.path.join(FRONTEND, "node_modules", ".cache"), ignore_errors=True)  # the cloud has no cache
    with tempfile.TemporaryDirectory() as out:
        env = {**os.environ, "CI": "true", "BUILD_PATH": out}
        for k in ("DISABLE_ESLINT_PLUGIN", "ESLINT_NO_DEV_ERRORS"):
            env.pop(k, None)
        r = subprocess.run(
            ["yarn", "build"], check=False, cwd=FRONTEND, env=env, capture_output=True, text=True, timeout=900
        )
        assert r.returncode == 0, (r.stdout + r.stderr)[-4000:]
        assert os.path.exists(os.path.join(out, "index.html"))
