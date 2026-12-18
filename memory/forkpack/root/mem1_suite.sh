#!/bin/bash
# MEM1: one full sa suite on /root/mem1wt (resumable per shard)
T=/root/mem1wt; SHA=$(git -C $T rev-parse --short HEAD); S=/root/mem1/suite_$SHA; mkdir -p $S
cd $T/backend; set -a; . /app/backend/.env; set +a
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=/root/.venv/bin/python
bash /root/ka/shards.sh $T sa $S >> $S/run.out 2>&1; git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
echo "sa $(date -u +%T) $(cat $S/shard_*.result.txt | grep -hE 'passed|failed' | tr '\n' '|') FAILED: $(grep -h '^FAILED' $S/shard_*.log | cut -c1-110 | tr '\n' ';')" > $S/summary.txt
