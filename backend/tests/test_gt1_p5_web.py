"""GT1: the release gate's row-7 website runner (tools/lab/p5_web.sh) gives every P5 leak lab what it reads, so no
side script is needed: the server URL to each lab that takes it from argv[1], and DEMO_PASSWORD to all of them."""

import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "tools" / "lab"
RUNNER = (LAB / "p5_web.sh").read_text()


def test_the_runner_runs_a4_a5_a6_with_demo_password():
    assert "export DEMO_PASSWORD=" in RUNNER
    assert "a4_leak.py" in RUNNER and re.search(r"for a in a5 a6; do", RUNNER)


def test_every_leak_lab_that_reads_a_url_gets_one():
    for a in ("a4", "a5", "a6"):
        src = (LAB / f"{a}_leak.py").read_text()
        if "sys.argv[1]" in src:  # A5, A6: API = sys.argv[1] + "/api"
            assert "${a}_leak.py http://127.0.0.1:$PORT" in RUNNER, a
        if "DEMO_PASSWORD" in src:
            assert "export DEMO_PASSWORD=" in RUNNER, a


def test_the_runner_fails_when_any_lab_fails_and_never_uses_the_app_db():
    assert "rc=$((rc | e))" in RUNNER and RUNNER.rstrip().endswith("exit $rc")
    assert '[ "$SRC" = "$DB_NAME" ] && {' in RUNNER  # a scratch copy of a lab source only
