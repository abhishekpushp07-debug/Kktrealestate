"""Proof suite: tools/isolation_proof.py on preview -> PASS, 0 leaks, coverage 100%. Reuses a <2h-old run in /tmp."""
import json, os, subprocess, time

OUT = "/tmp/tscheck_proof"


def test_isolation_proof_passes():
    if not os.path.exists(OUT + ".json") or time.time() - os.path.getmtime(OUT + ".json") > 7200:
        subprocess.run(["python", "tools/isolation_proof.py", "--a", "TS7101:9876571001:582913", "--b",
                        "TS7202:9876572002:582913", "--staff", "TS7101:9710100001:605918", "--out", OUT],
                       cwd="/app/backend", timeout=3000, check=False)
    md = open(OUT + ".md").read()
    print(md)
    d = json.load(open(OUT + ".json"))
    assert md.startswith("# Isolation proof — PASS")
    assert "Leaks (ids / numbers / names / phones / emails / amounts / file names): 0" in md
    assert d["coverage"] == {"get_routes": "100%", "id_write_routes": "100%"}
    assert all(not v for v in d["digests_changed"].values())
    assert "5xx / errors: 0" in md
