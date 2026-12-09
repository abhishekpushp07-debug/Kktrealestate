#!/bin/bash
# Q-252 x3 (20 phones at 60/min while the website mix runs), main, 1 worker, fresh volume copy each
O=/root/r8/lab; . /root/r8/lab.sh; O=/root/r8/lab; mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
for n in q252b_1 q252b_2 q252b_3; do grep -q "^STEP $n DONE" $O/steps.txt && continue
  fresh kkt_r8_oa; srv /app kkt_r8_oa 8062 1 > /dev/null; sleep 10
  (cd /app/backend && MONGO_URL=$LURL timeout 3000 $BASEPY /root/r8/q252.py --base http://127.0.0.1:8062 --db kkt_r8_oa --secs 60 --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8062"; sleep 3; echo "STEP $n DONE $(date -u +%T) $(tail -c 300 $O/$n.log | tr '\n' ' ')" >> $O/steps.txt; done
mongosh "$LURL/kkt_r8_oa" --quiet --eval 'db.dropDatabase()' > /dev/null; mongo_down
