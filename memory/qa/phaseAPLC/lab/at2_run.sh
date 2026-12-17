#!/bin/bash
# AT2 lab (JRN-1101 + REQ-1734) on a NEW fresh copy of the preview DB (private mongod 27141, read once).
# at2_run.sh OUTDIR TREE   (uses the BKA3a lab server scripts in memory/qa/phaseBKALIFE/lab/)
O=$1; W=${2:-/root/at2wt}; mkdir -p $O; T=$W/memory/qa/phaseBKALIFE/lab
cd $W/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python; B=http://127.0.0.1:8092; D=kkt_bka3a_lab
pkill -f "port 8092"; (bash $T/bka3a_srv.sh copy && bash $T/bka3a_srv.sh srv server 8092 $W) > $O/up.log 2>&1
$PY tools/lab/at2_lab.py --base $B --db $D --out $O/at2.json > $O/at2.txt 2>&1
pkill -f "port 8092"; echo "DONE $(date -u +%T)" >> $O/steps.txt
