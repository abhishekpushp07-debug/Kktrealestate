#!/bin/bash
# f3 probe: sa copy then rs copy, server = the candidate; rebuild loop runs the candidate's services (TREE)
O=/root/flk1lab/f3; C=/root/candwt; B=$C/memory/qa/phaseBKALIFE/lab/bka3a_srv.sh; W=/var/lib/kkt_lab/flk1wt
for side in sa rs; do
  [ -f $O/$side.json ] && continue
  if [ $side = rs ]; then RS=1 bash $B copy > $O/up_$side.log 2>&1; U=mongodb://127.0.0.1:27141; else bash $B copy > $O/up_$side.log 2>&1; U=mongodb://127.0.0.1:27141; fi
  bash $B srv server 8092 $C >> $O/up_$side.log 2>&1
  (cd $W/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL="$U" DB_NAME=kkt_bka3a_lab TREE=$C PYTHONPATH=$C/backend/tools/lab LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local && /root/.venv/bin/python tools/lab/f3_probe.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out $O/$side.json > $O/$side.txt 2>&1)
  pkill -f "uvicorn.*port 8092"
done
echo DONE >> $O/steps.txt
