#!/bin/bash
# ACC1: acc1_go.sh OUTDIR TREE TAG : the probe on a fresh replica-set copy and on a fresh standalone copy, server = TREE
O=$1; T=$2; G=$3; N=/root/acc1wt; B=$N/memory/qa/phaseBKALIFE/lab/bka3a_srv.sh; mkdir -p $O
for mode in rs sa; do
  RSV=; [ $mode = rs ] && RSV=1
  for i in 1 2 3; do RS=$RSV bash $B copy > $O/up_${G}_$mode.log 2>&1 && break; sleep 10; done
  bash $B srv server 8092 $T >> $O/up_${G}_$mode.log 2>&1
  (cd $N/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_bka3a_lab LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local && /root/.venv/bin/python tools/lab/acc1_probe.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out $O/${G}_$mode.json > $O/${G}_$mode.txt 2>&1)
done
pkill -f "uvicorn.*port 8092"; echo "DONE $G" >> $O/steps.txt
