#!/bin/bash
# KA chain 1 (resumable; one thing at a time): overload 3 x W1 + 3 x W2 on ka (Q-265/266, JRN-694..696), speed vs phase-oa2-r1
# interleaved x3 (Q-267), Q-252 x3 W1 interleaved oa2-r1 / ka, live-like boot (Q-269). Steps in /root/ka/runs/steps.txt.
. /root/ka/lab.sh
mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
for w in 1 2; do for r in 1 2 3; do
  n=ov_w${w}_run$r; step $n && continue
  fresh kkt_ka_vol; srv /root/kawt kkt_ka_vol 8061 $w > /dev/null
  FLAG=$([ $w = 2 ] && echo --w2 || echo --skip-receipt)
  (cd /root/kawt/backend && MONGO_URL=$LURL $KAPY tools/lab/oa2r1_lab.py --base http://127.0.0.1:8061 --db kkt_ka_vol --out $O/$n.json $FLAG \
    --overload-secs 60 > $O/$n.log 2>&1; echo "rc=$?" >> $O/$n.log)
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log; cp $O/srv_8061.ver $O/srv_$n.ver
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', d['overload']['status'])" 2>&1) noresp=$(grep -c 'No response returned' $O/srv_$n.log)"
done; done
mongosh "$LURL/kkt_ka_vol" --quiet --eval 'db.dropDatabase()' > /dev/null
mkdir -p /root/ka/labtmp
for i in 1 2 3; do
  step speed$i || { (cd /root/kawt/backend && MONGO_URL=$LURL KKT_LAB_TMP=/root/ka/labtmp KA_TREE=/root/kawt timeout 3600 $BASEPY /root/ka/arm.py \
    tools/lab/r3_speed_ab.py --r1 /root/oa2wt/backend --cur /root/kawt/backend --rounds 24 --out $O/speed$i.json > $O/speed$i.log 2>&1); mark speed$i "rc=$?"; }
done
for i in 1 2 3; do for t in oa2wt kawt; do
  n=q252_${t}_$i; step $n && continue
  fresh kkt_ka_q252; srv /root/$t kkt_ka_q252 8062 1 > /dev/null; sleep 10
  (cd /root/kawt/backend && MONGO_URL=$LURL timeout 3000 $BASEPY /root/oa2r1/q252_only.py --base http://127.0.0.1:8062 --db kkt_ka_q252 --secs 60 \
    --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8062"; sleep 3; cp $O/srv_8062.ver $O/srv_$n.ver
  mark $n "$(tail -1 $O/$n.log | cut -c1-80)"
done; done
mongosh "$LURL/kkt_ka_q252" --quiet --eval 'db.dropDatabase()' > /dev/null
step boot || {
  mongodump --uri="$PREVIEW_URL" --db=kkt_r5_src --archive --quiet | mongorestore --uri="$LURL" --archive --quiet --drop
  (cd /root/kawt/backend && MONGO_URL=$LURL DB_NAME=kkt_bk2_boot KA_TREE=/root/kawt timeout 5400 $BASEPY /root/ka/arm.py tools/lab/bk2_boot.py \
    --src kkt_r5_src --base-tree /app --expect /root/kawt/memory/qa/phaseOA2/boot_expected.json --out $O/boot.json > $O/boot.log 2>&1; echo "EXIT $?" >> $O/boot.log)
  mark boot "$(tail -1 $O/boot.log)"; }
mongo_down
echo "CHAIN1 DONE $(date -u +%T)" >> $O/steps.txt
