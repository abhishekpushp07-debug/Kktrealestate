#!/bin/bash
# R8 D1 fix pocket gates on /root/r8f1wt: full sa + rs 4x1, static
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
T=/root/r8f1wt; cd /root/r8
[ -f f1_sa/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $T sa /root/r8/f1_sa
[ -f f1_rs/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $T rs /root/r8/f1_rs
git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
[ -f f1_static/done ] || RUN=f1_static TREE=$T FILES="tests/test_static_gates.py tests/test_format_gate.py tests/test_round3.py tests/test_error_registry.py tests/test_r8f1_owner_app_lists.py tests/test_permission_matrix.py tests/test_mc4_wording.py" ./runf.sh sa
echo "F1 CHAIN DONE $(date -u +%T)" >> /root/r8/f1.txt
