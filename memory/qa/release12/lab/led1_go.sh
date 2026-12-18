#!/bin/bash
# LED1 lab: led1_go.sh OUTDIR  (fresh copies only; before = /app (main), after = /root/led1wt)
O=$1; N=/root/led1wt; B=$N/memory/qa/phaseBKALIFE/lab/bka3a_srv.sh; mkdir -p $O
step() { echo "$1 $(date -u +%T)" >> $O/steps.txt; }
lab() {  # lab PART TREE OUT : the probe tool, with TREE's services on the path (rebuild = that tree's code)
  (cd $N/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_bka3a_lab \
    LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PYTHONPATH=$2/backend && \
    /root/.venv/bin/python tools/lab/led1_probe.py $1 --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out $3 > $3.txt 2>&1)
}
for side in before after; do
  T=/app; [ $side = after ] && T=$N
  for i in 1 2 3; do RS=1 bash $B copy > $O/up_$side.log 2>&1 && break; sleep 10; done; grep -q copied $O/up_$side.log || exit 1
  bash $B srv server 8092 $T >> $O/up_$side.log 2>&1
  curl -s localhost:8092/api/health | grep -o '"transaction_mode":"[^"]*"' >> $O/up_$side.log
  lab probe $T $O/probe_$side.json; lab twin $T $O/twin_$side.json; lab speed $T $O/speed_$side.json; step $side
done
(cd $N/backend && /root/.venv/bin/python tools/lab/led1_probe.py cmp $O/twin_before.json $O/twin_after.json > $O/twin_cmp.json)
bash $B copy > $O/up_sa.log 2>&1 && bash $B srv server 8092 $N >> $O/up_sa.log 2>&1
curl -s localhost:8092/api/health | grep -o '"transaction_mode":"[^"]*"' >> $O/up_sa.log
lab probe $N $O/probe_standalone.json; step standalone
pkill -f "uvicorn.*port 8092"
RS=1 bash $B copy > $O/up_fin.log 2>&1 && OLD=/app W=$N bash $N/memory/qa/release12/lab/trf1_fin.sh $O/fin > $O/fin.log 2>&1; step fin
pkill -f "uvicorn.*port 8092"; step DONE
