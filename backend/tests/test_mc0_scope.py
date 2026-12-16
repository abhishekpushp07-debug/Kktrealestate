"""MC0 REQ-993/994, Q-188/189: the scope check (MC1: a ratchet — fails if the count rises above tests/mc1_scope_ratchet.json) and
the data-map completeness cross-check (every collection, route and background job is in data_map.json)."""

import json
import os
import subprocess
import sys

from pymongo import MongoClient

from tools import mc0_map

TEST_DB = os.environ.get("KKT_TEST_DB", "kkt_test")
MAP = json.loads(mc0_map.OUT.read_text())
TEST_ONLY = {"fence_beats"}  # tests/test_phase3i_leader_fence.py's own rows


RATCHET = mc0_map.BACKEND / "tests" / "mc1_scope_ratchet.json"


def test_scope_check_ratchet():
    """MC1 REQ-1000 (Q-190): the unscoped business query count may only go down — never above the recorded number."""
    sites, _ = mc0_map.scan_queries()
    bad = [s for s in sites if s["status"] == "not scoped"]
    lines = [f"{s['risk']:6} {s['file']}:{s['line']} {s['collection']}.{s['op']} ({s['function']})" for s in bad]
    allowed = json.loads(RATCHET.read_text())["unscoped"]
    out = "/tmp/mc0_unscoped_queries.txt"
    with open(out, "w") as f:
        f.write(
            f"unscoped business query sites: {len(bad)} (ratchet {allowed}, MC0 baseline {MAP['summary']['unscoped']})\n"
        )
        f.write("\n".join(sorted(lines)) + "\n")
    print(f"MC1 scope check: {len(bad)} unscoped business query sites (ratchet {allowed}) — list in {out}")
    assert sites
    assert len(bad) <= allowed, f"unscoped business queries rose to {len(bad)} (ratchet {allowed}) — see {out}"


def test_q188_every_collection_route_and_job_is_in_the_map():
    names = {c["name"] for c in MAP["collections"]}
    _, code = mc0_map.scan_queries()
    dbn = set(MongoClient(os.environ["MONGO_URL"])[TEST_DB].list_collection_names()) - TEST_ONLY
    missing_c = sorted(((code - {"*dynamic*"}) | {c for c in dbn if not c.startswith("system.")}) - names)
    have_r = {(r["method"], r["path"]) for r in MAP["routes"]}
    run = subprocess.run(
        [sys.executable, "tools/mc0_map.py", "--routes-only"],
        cwd=mc0_map.BACKEND,
        capture_output=True,
        text=True,
        timeout=120,
    )  # fmt: skip — own process: no app import here
    now = json.loads(run.stdout.strip().splitlines()[-1])
    missing_r = sorted({(r["method"], r["path"]) for r in now} - have_r)
    missing_j = sorted(set(mc0_map.jobs()["named"]) - set(MAP["jobs"]["named"]))
    assert not (missing_c or missing_r or missing_j), {"collections": missing_c, "routes": missing_r, "jobs": missing_j}
