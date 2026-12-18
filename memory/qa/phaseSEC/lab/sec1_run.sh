#!/bin/bash
# SEC1 lab on ONE new fresh copy of the preview DB (private mongod 27141, read once): sec1_run.sh OUTDIR TREE PART...
# parts run in order on that copy: seed probe reads cross scope run1 (scope/run1 take ROUTES=a,b from the env); SRV=TREE serves another tree (the before run: /app at 12.1.0)
O=$1; W=$2; shift 2; mkdir -p $O; T=$W/memory/qa/phaseBKALIFE/lab
cd $W/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python; B=http://127.0.0.1:8092; D=kkt_bka3a_lab
pkill -f "port 8092"; (bash $T/bka3a_srv.sh copy && bash $T/bka3a_srv.sh srv server 8092 ${SRV:-$W}) > $O/up.log 2>&1
for P in "$@"; do
  $PY tools/lab/sec1_lab.py $P --base $B --db $D --out $O/$P.json --routes "${ROUTES:-}" > $O/$P.txt 2>&1
  echo "$P DONE $(date -u +%T)" >> $O/steps.txt; sleep 65  # the per-IP limit (120/60s) before the next part logs in
done
pkill -f "port 8092"
