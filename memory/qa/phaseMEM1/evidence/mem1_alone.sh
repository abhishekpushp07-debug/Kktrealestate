#!/bin/bash
# R1222 A: test_ci_build.py alone 3x under the harness (shards.sh sa, private mongod) on /root/mem1wt; resumable per run.
# Peak sampled every 1 s (memory.current, inactive_file, current-inactive); memwatch.log keeps its own 10 s lines.
T=/root/mem1wt; SHA=$(git -C $T rev-parse --short HEAD)
cd $T/backend; set -a; . /app/backend/.env; set +a
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=/root/.venv/bin/python
for n in 1 2 3; do
  S=/root/r1222/mem1_alone_${SHA}_$n; [ -f $S/peak.json ] && continue; mkdir -p $S
  echo tests/test_ci_build.py > $S/files.txt
  ( mc=0; mi=0; mp=0; t0=$(date -u +%T)
    while [ ! -f $S/done.txt ]; do
      c=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 )); i=$(( $(awk '$1=="inactive_file"{print $2}' /sys/fs/cgroup/memory.stat) / 1048576 ))
      [ $c -gt $mc ] && mc=$c && mi=$i; [ $((c - i)) -gt $mp ] && mp=$((c - i))
      echo "{\"start\": \"$t0\", \"current_peak_mb\": $mc, \"inactive_file_at_current_peak_mb\": $mi, \"unreclaimable_peak_mb\": $mp}" > $S/peak.tmp; sleep 1
    done ) & W=$!
  bash /root/ka/shards.sh $T sa $S >> $S/run.out 2>&1
  wait $W; mv $S/peak.tmp $S/peak.json
  git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
done
echo "DONE $(date -u +%T)" > /root/r1222/mem1_alone_${SHA}.done
