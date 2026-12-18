#!/bin/bash
# R1222 C: the 12.2.2 release suite on /root/cand1222wt: full sa, then full rs (4 shards x 1 worker each, one at a time).
# Resumable: shards.sh skips finished shards; a finished mode has summary.txt. Re-run this script after a restart.
T=/root/cand1222wt; SHA=$(git -C $T rev-parse --short HEAD)
cd $T/backend; set -a; . /app/backend/.env; set +a
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=/root/.venv/bin/python
for MODE in sa rs; do
  S=/root/r1222/suite_${SHA}_$MODE; mkdir -p $S; [ -f $S/summary.txt ] && continue
  bash /root/ka/shards.sh $T $MODE $S >> $S/run.out 2>&1; git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
  echo "$MODE $(date -u +%T) $(cat $S/shard_*.result.txt | grep -hE 'passed|failed' | tr '\n' '|') FAILED: $(grep -h '^FAILED' $S/shard_*.log | cut -c1-110 | tr '\n' ';')" > $S/summary.txt
done
echo "DONE $(date -u +%T)" > /root/r1222/suite_$SHA.done
