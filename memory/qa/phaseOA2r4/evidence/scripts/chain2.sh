#!/bin/bash
# OA2-r4 chain 2 (after chain1; resumable): bursts again with the final harness (burst2_*), speed vs main x3 (Q-291), Q-252 x3 interleaved,
# live-like boot, then the full suites sa/rs, isolation, static. One thing at a time.
while ! grep -q "CHAIN1 DONE" /root/oa2r4/runs/steps.txt 2>/dev/null; do sleep 30; done
. /root/oa2r4/lab.sh
mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
MAIN=/var/lib/kkt_lab/r4_mainwt; R4=/root/oa2r4wt
b() {  # b NAME TREE W
  local n=$1; step $n && return
  fresh kkt_r4_vol; INFLIGHT=64 srv $2 kkt_r4_vol 8061 $3 > /dev/null
  (cd $R4/backend && MONGO_URL=$LURL timeout 1800 $BASEPY tools/lab/oa2r4_burst.py --base http://127.0.0.1:8061 --db kkt_r4_vol --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', {k:(v['owner_status'],v['web_during_status'],v['web_p95_change_pct'],v['stale_retry']) for k,v in d.items() if k!='PASS'})" 2>&1 | cut -c1-300) shed_log=$(grep -c 'shedding' $O/srv_$n.log)"
}
b burst2_main_w1 $MAIN 1
for w in 1 2; do for r in 1 2 3; do b burst2_r4_w${w}_$r $R4 $w; done; done
mkdir -p /root/oa2r4/labtmp
for i in 1 2 3; do step speed$i || { (cd $R4/backend && MONGO_URL=$LURL KKT_LAB_TMP=/root/oa2r4/labtmp timeout 3600 $BASEPY tools/lab/r3_speed_ab.py --r1 $MAIN/backend --cur $R4/backend --rounds 24 --out $O/speed$i.json > $O/speed$i.log 2>&1); mark speed$i "rc=$?"; }; done
for i in 1 2 3; do for t in main r4; do
  n=q252_${t}_$i; step $n && continue
  T=$([ $t = main ] && echo $MAIN || echo $R4)
  fresh kkt_r4_q252; srv $T kkt_r4_q252 8062 1 > /dev/null; sleep 10
  (cd $R4/backend && MONGO_URL=$LURL timeout 3000 $BASEPY /root/oa2r1/q252_only.py --base http://127.0.0.1:8062 --db kkt_r4_q252 --secs 60 --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8062"; sleep 3; mark $n "$(tail -1 $O/$n.log | cut -c1-80)"
done; done
step boot || {
  mongodump --uri="$PREVIEW_URL" --db=kkt_r5_src --archive --quiet | mongorestore --uri="$LURL" --archive --quiet --drop
  (cd $R4/backend && MONGO_URL=$LURL DB_NAME=kkt_bk2_boot timeout 5400 $BASEPY tools/lab/bk2_boot.py --src kkt_r5_src --base-tree /var/lib/kkt_lab/r4_r7wt \
    --expect $R4/memory/qa/phaseOA2/boot_expected.json --out $O/boot.json > $O/boot.log 2>&1; echo "EXIT $?" >> $O/boot.log)
  mark boot "$(tail -1 $O/boot.log)"; }
mongo_down
cd /root/oa2r4
[ -f full_sa/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $R4 sa /root/oa2r4/full_sa
[ -f full_rs/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $R4 rs /root/oa2r4/full_rs
git -C $R4 checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
[ -f iso_r4/done ] || ./iso.sh r4 $R4 > /dev/null 2>&1
[ -f static/done ] || RUN=static TREE=$R4 FILES="tests/test_static_gates.py tests/test_format_gate.py tests/test_round3.py tests/test_error_registry.py tests/test_oa2r4_lane.py tests/test_ka_keepalive.py tests/test_oa2_owner_app_reports.py tests/test_oa2r1_cold_gate.py tests/test_oa1_owner_app.py" ./runf.sh sa
echo "CHAIN2 DONE $(date -u +%T)" >> /root/oa2r4/runs/steps.txt
