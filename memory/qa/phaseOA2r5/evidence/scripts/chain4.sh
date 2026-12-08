#!/bin/bash
# OA2-r5 chain 3: restart control with NO flood (what part of JRN-755's time is the flood's), after chain2's timing runs.
true
. /root/oa2r5/lab.sh
mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local INFLIGHT=64
R5=/root/oa2r5wt; T=$R5/backend/tools/lab
for r in 1 2; do n=restart_fresh_w1_$r; step $n && continue
  fresh kkt_r5_ctl4; srv $R5 kkt_r5_ctl4 8065 1 > /dev/null
  (cd $R5/backend && MONGO_URL=$LURL $BASEPY $T/oa2r5_flood.py setup --base http://127.0.0.1:8065 --db kkt_r5_ctl4 --key-file $O/$n.key --out $O/${n}_setup.json > $O/${n}_setup.log 2>&1)
  (cd $R5/backend && $BASEPY $T/oa2r5_flood.py flood_only --fresh-tokens --base http://127.0.0.1:8065 --db x --secs 100 --out $O/${n}_flood.json > $O/${n}_flood.log 2>&1) &
  fp=$!; sleep 10
  t0=$(date +%s.%N); mp=$(pgrep -f "uvicorn server:app --host 127.0.0.1 --port 8065" | head -1); pkill -9 -P $mp; kill -9 $mp
  for i in $(seq 100); do ss -ltn | grep -q ":8065 " || break; sleep 0.1; done
  (srv $R5 kkt_r5_ctl4 8065 1 > /dev/null) &
  sleep 2; for i in $(seq 300); do curl -sf localhost:8065/api/health > /dev/null && break; sleep 0.2; done; t1=$(date +%s.%N)
  (cd $R5/backend && $BASEPY $T/oa2r5_flood.py first --base http://127.0.0.1:8065 --db x --key-file $O/$n.key --out $O/${n}_first.json > $O/${n}_first.log 2>&1)
  wait $fp; wait; pkill -f "port 8065"; sleep 3; cp $O/srv_8065.log $O/srv_$n.log; rm -f $O/$n.key
  mark $n "health_up=$(python3 -c "print(round($t1-$t0,1))")s first=$(tr -d '\n ' < $O/${n}_first.json | cut -c1-120) flood=$(tr -d '\n ' < $O/${n}_flood.json | cut -c1-120)"
done
mongosh "$LURL/kkt_r5_ctl4" --quiet --eval 'db.dropDatabase()' > /dev/null
echo "CHAIN4 DONE $(date -u +%T)" >> $O/steps.txt
