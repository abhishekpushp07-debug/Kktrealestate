#!/bin/bash
# SPD1 release 12.2.3 suites on the candidate (sa + rs), ALONE, resumable per shard.
T=/root/cand1223; SHA=$(git -C $T rev-parse --short HEAD); O=/root/spd1/suite_$SHA; mkdir -p $O
cd $T/backend; set -a; . /app/backend/.env; set +a
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=/root/.venv/bin/python
restore() { git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null; }
sumup() { echo "$1 $(date -u +%T) $(cat $O/$1/shard_*.result.txt | grep -hE 'passed|failed' | tr '\n' '|') FAILED: $(grep -h '^FAILED' $O/$1/shard_*.log | cut -c1-110 | tr '\n' ';')" > $O/$1/summary.txt; }
for R in sa rs; do mkdir -p $O/$R; [ -f $O/$R/summary.txt ] || { bash /root/ka/shards.sh $T $R $O/$R >> $O/$R/run.out 2>&1; restore; sumup $R; }; done
echo "DONE $(date -u +%T)" > $O/done.txt
