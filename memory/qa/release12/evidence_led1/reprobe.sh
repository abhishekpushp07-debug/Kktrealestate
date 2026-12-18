#!/bin/bash
N=/root/led1wt; B=$N/memory/qa/phaseBKALIFE/lab/bka3a_srv.sh; O=/root/l1
for side in before after; do
  T=/app; [ $side = after ] && T=$N
  RS=1 bash $B copy > $O/rp_up_$side.log 2>&1; bash $B srv server 8092 $T >> $O/rp_up_$side.log 2>&1
  for part in ${PARTS:-probe twin speed}; do
    (cd $N/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_bka3a_lab LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PYTHONPATH=$T/backend TREE=$T && /root/.venv/bin/python tools/lab/led1_probe.py $part --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out $O/${part}3_$side.json > $O/${part}3_$side.txt 2>&1)
  done
done
pkill -f "uvicorn.*port 8092"; (cd $N/backend && /root/.venv/bin/python tools/lab/led1_probe.py cmp $O/twin3_before.json $O/twin3_after.json > $O/twin3_cmp.json); echo DONE > $O/rp4.done
