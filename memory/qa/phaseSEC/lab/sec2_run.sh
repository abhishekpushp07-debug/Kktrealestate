#!/bin/bash
# sec2_run.sh OUTDIR [ONLY] : the SEC2 matrix on the running lab (sec2_srv.sh copy + srv first; a fresh copy per full run)
O=$1; mkdir -p $O; W=${W:-/root/sec2wt}
cd $W/backend && set -a && . /app/backend/.env && set +a
export MONGO_URL="mongodb://127.0.0.1:27144/?replicaSet=rs2" LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
/root/.venv/bin/python tools/lab/sec2_lab.py --base http://127.0.0.1:8094 --db kkt_sec2_lab --out $O/matrix.json --rows ${ROWS:-/root/sec2/rows} ${2:+--only "$2"} >> $O/matrix.txt 2>&1
echo "DONE $(date -u +%T)" >> $O/steps.txt
