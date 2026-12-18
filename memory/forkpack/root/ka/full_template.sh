#!/bin/bash
# standard full suite (sa 4 shards × 1 worker) for a worktree: full_template.sh WT OUTDIR   (recovered from stp/full.sh, DSK tar)
cd $1/backend && set -a && . /app/backend/.env && set +a
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
O=$2/sa; rm -rf $O; mkdir -p $O
PY=/root/.venv/bin/python bash /root/ka/shards.sh $1 sa $O > $O/run.out 2>&1
echo "DONE $(date -u +%T) $(cat $O/shard_*.result.txt | grep -hE 'passed|failed' | tr '\n' '|')" > $2/full.done
