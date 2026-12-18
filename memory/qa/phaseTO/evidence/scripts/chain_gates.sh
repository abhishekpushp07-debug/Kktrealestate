#!/bin/bash
# TO gates (after the after-proof chain): full suites 4x1 sa + rs, 2 shuffled-order full runs, isolation, static.
while ! grep -q "DONE after" /root/to/proof_after.txt 2>/dev/null; do sleep 30; done
cd /root/to; T=/root/towt
[ -f full_sa/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $T sa /root/to/full_sa
[ -f full_rs/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $T rs /root/to/full_rs
git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
[ -f shuf1/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $T sa /root/to/shuf1
[ -f shuf2/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $T rs /root/to/shuf2
git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
[ -f iso_to/done ] || ./iso.sh to $T > /dev/null 2>&1
[ -f static/done ] || RUN=static TREE=$T FILES="tests/test_static_gates.py tests/test_format_gate.py tests/test_round3.py tests/test_error_registry.py tests/test_phase5s_s4_nightly_heal.py" ./runf.sh sa
echo "GATES DONE $(date -u +%T)" >> /root/to/proof_after.txt
