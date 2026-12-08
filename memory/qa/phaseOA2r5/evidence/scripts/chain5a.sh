#!/bin/bash
# OA2-r5 chain 1 (resumable): fake-token floods (Q-292, JRN-754), unlink (JRN-756), restart (JRN-755) + sub-lane size probes,
# r4 burst set + KA overload (JRN-757). Production cap API_MAX_INFLIGHT 64 for the owner-lane runs.
. /root/oa2r5/lab5.sh
mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local INFLIGHT=64
MAIN=/var/lib/kkt_lab/r4_mainwt; R5=/root/oa2r5wt; T=$R5/backend/tools/lab
fl() {  # fl NAME TREE W MODE [unverified]
  local n=$1 t=$2 w=$3 m=$4 u=${5:-}
  step $n && return
  fresh kkt_r5_vol
  if [ -n "$u" ]; then export OWNER_APP_MAX_UNVERIFIED=$u; else unset OWNER_APP_MAX_UNVERIFIED; fi
  srv $t kkt_r5_vol 8061 $w > /dev/null
  (cd $R5/backend && MONGO_URL=$LURL timeout 1800 $BASEPY $T/oa2r5_flood.py $m --base http://127.0.0.1:8061 --db kkt_r5_vol --secs 30 --out $O/$n.json > $O/$n.log 2>&1)
  unset OWNER_APP_MAX_UNVERIFIED
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', d.get('phone_share_200'), d.get('phone_status'), d.get('fake_status'), d.get('web_during_status'), d.get('five_xx'), d.get('unlink',''))" 2>&1 | cut -c1-330) tb=$(grep -c Traceback $O/srv_$n.log)"
}
rs() {  # rs NAME W [unverified] [fresh]: restart during a flood, then the real phone's first 200
  local n=$1 w=$2 u=${3:-} fr=${4:+--fresh-tokens}
  step $n && return
  fresh kkt_r5_vol
  if [ -n "$u" ]; then export OWNER_APP_MAX_UNVERIFIED=$u; else unset OWNER_APP_MAX_UNVERIFIED; fi
  srv $R5 kkt_r5_vol 8061 $w > /dev/null
  (cd $R5/backend && MONGO_URL=$LURL $BASEPY $T/oa2r5_flood.py setup --base http://127.0.0.1:8061 --db kkt_r5_vol --key-file $O/$n.key --out $O/${n}_setup.json > $O/${n}_setup.log 2>&1)
  (cd $R5/backend && $BASEPY $T/oa2r5_flood.py flood_only $fr --base http://127.0.0.1:8061 --db x --secs 100 --out $O/${n}_flood.json > $O/${n}_flood.log 2>&1) &
  local fp=$!; sleep 10
  local t0=$(date +%s.%N)
  local mp=$(pgrep -f "uvicorn server:app --host 127.0.0.1 --port 8061" | head -1)
  pkill -9 -P $mp; kill -9 $mp; for i in $(seq 100); do ss -ltn | grep -q ":8061 " || break; sleep 0.1; done  # the restart (hard stop)
  (srv $R5 kkt_r5_vol 8061 $w > /dev/null) &
  sleep 2; for i in $(seq 300); do curl -sf localhost:8061/api/health > /dev/null && break; sleep 0.2; done
  local t1=$(date +%s.%N)
  (cd $R5/backend && $BASEPY $T/oa2r5_flood.py first --base http://127.0.0.1:8061 --db x --key-file $O/$n.key --out $O/${n}_first.json > $O/${n}_first.log 2>&1)
  wait $fp; wait
  unset OWNER_APP_MAX_UNVERIFIED
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log; rm -f $O/$n.key
  mark $n "health_up_after_restart=$(python3 -c "print(round($t1-$t0,1))")s first=$(cat $O/${n}_first.json | tr -d '\n ' | cut -c1-120) flood=$(python3 -c "import json;d=json.load(open('$O/${n}_flood.json'));print(d['fake_status'])") tb=$(grep -c Traceback $O/srv_$n.log)"
}
fl flood_main_w1 $MAIN 1 flood
for r in 1 2 3; do fl flood_r5_w1_$r $R5 1 flood; done
for r in 1 2 3; do fl flood_r5_w2_$r $R5 2 flood; done
fl unlink_r5_w1_1 $R5 1 unlink
for r in 1 2; do fl unlink_r5_w2_$r $R5 2 unlink; done
for r in 1 2; do rs restart_r5_w1_$r 1; done
for r in 1 2; do rs restart_r5_w2_$r 2; done
for r in 1 2 3; do rs restart_fresh_r5_w1_$r 1 "" fresh; done
for r in 1 2 3; do rs restart_fresh_r5_w2_$r 2 "" fresh; done
br() {
  local n=$1 w=$2; step $n && return
  fresh kkt_r5_vol; srv $R5 kkt_r5_vol 8061 $w > /dev/null
  (cd $R5/backend && MONGO_URL=$LURL timeout 1800 $BASEPY $T/oa2r4_burst.py --base http://127.0.0.1:8061 --db kkt_r5_vol --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', {k:(v['owner_status'],v['web_during_status'],v['dropped_types']) for k,v in d.items() if k!='PASS'})" 2>&1 | cut -c1-300)"
}
for r in 1 2 3; do br burst_r5_w1_$r 1; done
for r in 1 2 3; do br burst_r5_w2_$r 2; done
export INFLIGHT=256
for w in 1 2; do for r in 1 2 3; do
  n=ov_w${w}_run$r; step $n && continue
  fresh kkt_r5_vol; srv $R5 kkt_r5_vol 8061 $w > /dev/null
  FLAG=$([ $w = 2 ] && echo --w2 || echo --skip-receipt)
  (cd $R5/backend && MONGO_URL=$LURL $BASEPY $T/oa2r1_lab.py --base http://127.0.0.1:8061 --db kkt_r5_vol --out $O/$n.json $FLAG --overload-secs 60 > $O/$n.log 2>&1)
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', d['overload']['status'])" 2>&1) noresp=$(grep -c 'No response returned' $O/srv_$n.log)"
done; done
mongosh "$LURL/kkt_r5_vol" --quiet --eval 'db.dropDatabase()' > /dev/null
echo "CHAIN5a DONE $(date -u +%T)" >> $O/steps.txt
