#!/bin/bash
# OA2-r5 chain 5c: 3 more interleaved phone A/B pairs (Q-293 second half; 6 pairs in all), after chain5b.
while ! grep -q "CHAIN5b DONE" /root/oa2r5/runs5/steps.txt 2>/dev/null; do sleep 30; done
. /root/oa2r5/lab5.sh
mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
MAIN=/var/lib/kkt_lab/r4_mainwt; R5=/root/oa2r5wt
for r in 4 5 6; do for t in r5 main; do n=phone_${t}_$r; step $n && continue
  tree=$([ $t = main ] && echo $MAIN || echo $R5); fresh kkt_r5_vol; srv $tree kkt_r5_vol 8063 1 > /dev/null
  (cd $R5/backend && MONGO_URL=$LURL $BASEPY tools/lab/oa2r5_flood.py phone --base http://127.0.0.1:8063 --db kkt_r5_vol --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8063"; sleep 3; mark $n "$(tail -1 $O/$n.log | cut -c1-200)"
done; done
mongosh "$LURL/kkt_r5_vol" --quiet --eval 'db.dropDatabase()' > /dev/null
mongo_down
echo "CHAIN5c DONE $(date -u +%T)" >> $O/steps.txt
