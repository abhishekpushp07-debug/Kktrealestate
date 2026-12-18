#!/bin/bash
# OA2-r5 chain 2 (after chain1; resumable): speed vs main x3 (Q-293), live-like boot, full suites sa/rs, isolation, static.
while ! grep -q "CHAIN5a DONE" /root/oa2r5/runs5/steps.txt 2>/dev/null; do sleep 30; done
. /root/oa2r5/lab5.sh
mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
MAIN=/var/lib/kkt_lab/r4_mainwt; R5=/root/oa2r5wt
step xproc || {
  fresh kkt_r5_vol; srv $R5 kkt_r5_vol 8063 1 > /dev/null; srv $R5 kkt_r5_vol 8064 1 > /dev/null
  (cd $R5/backend && MONGO_URL=$LURL $BASEPY tools/lab/oa2r5_flood.py xproc --base http://127.0.0.1:8063 --base2 http://127.0.0.1:8064 --db kkt_r5_vol --out $O/xproc.json > $O/xproc.log 2>&1)
  pkill -f "port 8063"; pkill -f "port 8064"; sleep 3
  mark xproc "$(tail -1 $O/xproc.log | cut -c1-300)"; }
for r in 1 2 3; do for t in main r5; do n=phone_${t}_$r; step $n && continue
  tree=$([ $t = main ] && echo $MAIN || echo $R5); fresh kkt_r5_vol; srv $tree kkt_r5_vol 8063 1 > /dev/null
  (cd $R5/backend && MONGO_URL=$LURL $BASEPY tools/lab/oa2r5_flood.py phone --base http://127.0.0.1:8063 --db kkt_r5_vol --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8063"; sleep 3; mark $n "$(tail -1 $O/$n.log | cut -c1-200)"
done; done
mkdir -p /root/oa2r5/labtmp
for i in 1 2 3; do step speed$i || { (cd $R5/backend && MONGO_URL=$LURL KKT_LAB_TMP=/root/oa2r5/labtmp timeout 3600 $BASEPY tools/lab/r3_speed_ab.py --r1 $MAIN/backend --cur $R5/backend --rounds 24 --out $O/speed$i.json > $O/speed$i.log 2>&1); mark speed$i "rc=$?"; }; done
step boot || {
  mongodump --uri="$PREVIEW_URL" --db=kkt_r5_src --archive --quiet | mongorestore --uri="$LURL" --archive --quiet --drop
  (cd $R5/backend && MONGO_URL=$LURL DB_NAME=kkt_bk2_boot timeout 5400 $BASEPY tools/lab/bk2_boot.py --src kkt_r5_src --base-tree /var/lib/kkt_lab/r4_r7wt \
    --expect $R5/memory/qa/phaseOA2/boot_expected.json --out $O/boot.json > $O/boot.log 2>&1; echo "EXIT $?" >> $O/boot.log)
  mark boot "$(tail -1 $O/boot.log)"; }
mongo_down
cd /root/oa2r5
[ -f full5_sa/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $R5 sa /root/oa2r5/full5_sa
[ -f full5_rs/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $R5 rs /root/oa2r5/full5_rs
git -C $R5 checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
[ -f iso_r5b/done ] || ./iso.sh r5b $R5 > /dev/null 2>&1
[ -f static5/done ] || RUN=static5 TREE=$R5 FILES="tests/test_static_gates.py tests/test_format_gate.py tests/test_round3.py tests/test_error_registry.py tests/test_oa2r5_fair_lane.py tests/test_oa2r4_lane.py tests/test_ka_keepalive.py tests/test_oa2_owner_app_reports.py tests/test_oa2r1_cold_gate.py tests/test_oa1_owner_app.py tests/test_oa0_docs.py" ./runf.sh sa
[ -f j753_main5/done ] || { cp $R5/backend/tests/test_oa2r5_fair_lane.py $MAIN/backend/tests/; RUN=j753_main5 TREE=$MAIN FILES=tests/test_oa2r5_fair_lane.py ./runf.sh sa; rm -f $MAIN/backend/tests/test_oa2r5_fair_lane.py; }
[ -f j753_r5b/done ] || RUN=j753_r5b TREE=$R5 FILES="tests/test_oa2r5_fair_lane.py tests/test_oa2r4_lane.py" ./runf.sh sa
echo "CHAIN5b DONE $(date -u +%T)" >> /root/oa2r5/runs5/steps.txt
