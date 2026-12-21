#!/bin/bash
# ORD2 (A) pre-gate: acceptance dump, then test_startup_idempotent_on_pre_phase7_db 3x rs on 12.2.8 (/app) and 3x on ord2.
cd /root/ord2; rm -rf acc; bash acc.sh > acc.out 2>&1
. /app/backend/.env 2>/dev/null; set -a; . /app/backend/.env; set +a
export PYTHONPATH=/root/dep/diag PYARGS="-p flake_diag" FLAKE_DIAG_OUT=/root/ord2/su_flake.jsonl KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=/root/.venv/bin/python
for run in m1 m2 m3 o1 o2 o3; do
  T=/var/lib/kkt_lab/ord2kwt; [ "${run:0:1}" = m ] && T=/app
  O=/root/ord2/su_$run; rm -rf $O; mkdir -p $O; echo tests/test_startup_migrations.py > $O/shard_1.txt; : > $O/shard_2.txt; : > $O/shard_3.txt; : > $O/shard_4.txt
  bash /root/c129/shards.sh $T rs $O > $O/run.out 2>&1
  git -C $T checkout -- memory/qa/phase2/connection_matrix.md memory/qa/reports/status.md 2>/dev/null
  echo "$run $T $(cat $O/shard_1.result.txt) | $(grep -o "integrity findings: [^\\\\]*" $O/shard_1.log | head -2 | cut -c1-300 | tr '\n' ' ')" >> /root/ord2/su_steps.txt
done
echo "PRE DONE $(date -u +%T)" >> /root/ord2/su_steps.txt
