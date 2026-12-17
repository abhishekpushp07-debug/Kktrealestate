#!/bin/bash
# TRF1 / AGR1 lab (12.1.2) on ONE new fresh copy: trf1_run.sh OUTDIR TREE PART...  parts: actions run lock (in order, one copy)
# SRV=TREE serves another tree from the same copy (the before side: SRV=/app, 12.1.1); TREE gives the tools
O=$1; W=$2; shift 2; mkdir -p $O; T=$W/memory/qa/phaseBKALIFE/lab
cd $W/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python; B=http://127.0.0.1:8092; D=kkt_bka3a_lab
pkill -f "port 8092"; (bash $T/bka3a_srv.sh copy && bash $T/bka3a_srv.sh srv server 8092 ${SRV:-$W}) > $O/up.log 2>&1
for P in "$@"; do
  $PY tools/lab/trf1_lab.py $P --base $B --db $D --out $O/$P.json > $O/$P.txt 2>&1
  echo "$P DONE $(date -u +%T)" >> $O/steps.txt; sleep 65  # the per-IP limit (120/60s) before the next part logs in
done
pkill -f "port 8092"
