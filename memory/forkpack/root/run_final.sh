#!/bin/bash
# 3 consecutive full-suite runs; stops at the first failing run.
cd /app/backend
for n in 1 2 3; do
  log=/app/memory/qa/phase1/pytest_final_run$n.log
  echo "# run $n started $(date -u +%FT%TZ) at $(git -C /app rev-parse --short HEAD): python -m pytest -n 2 -q -p no:cacheprovider" > $log
  python -m pytest -n 2 -q -p no:cacheprovider >> $log 2>&1
  rc=$?
  echo "# run $n finished $(date -u +%FT%TZ) exit=$rc" >> $log
  [ $rc -ne 0 ] && exit $rc
done
