#!/bin/bash
# OA2-r4 chain 1 (resumable): lab bursts (Q-290, JRN-748/749) at the production cap (API_MAX_INFLIGHT 64):
# main (control, expect FAIL) 1w; oa2r4 lane 16/4: 3 x 1w + 3 x 2w; lane-size probes 8 and 32 (1w); then the KA overload 3x1w + 3x2w on oa2r4.
. /root/oa2r4/lab.sh
mongo_up
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local INFLIGHT=64
run() {  # run NAME TREE W [lane]
  local n=$1 t=$2 w=$3 lane=${4:-}
  step $n && return
  fresh kkt_r4_vol
  if [ -n "$lane" ]; then export OWNER_APP_MAX_INFLIGHT=$lane; else unset OWNER_APP_MAX_INFLIGHT; fi
  srv $t kkt_r4_vol 8061 $w > /dev/null; unset OWNER_APP_MAX_INFLIGHT
  (cd /root/oa2r4wt/backend && MONGO_URL=$LURL timeout 1800 $BASEPY tools/lab/oa2r4_burst.py --base http://127.0.0.1:8061 --db kkt_r4_vol --out $O/$n.json > $O/$n.log 2>&1)
  curl -s localhost:8061/api/ops/health > /dev/null
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', {k:(v['owner_status'],v['web_during_status'],v['web_p95_change_pct']) for k,v in d.items() if k!='PASS'})" 2>&1 | cut -c1-300) 5xx_log=$(grep -c 'shedding' $O/srv_$n.log)"
}
run burst_main_w1 /app 1
for r in 1 2 3; do run burst_r4_w1_$r /root/oa2r4wt 1; done
for r in 1 2 3; do run burst_r4_w2_$r /root/oa2r4wt 2; done
run burst_r4_lane8_w1 /root/oa2r4wt 1 8
run burst_r4_lane32_w1 /root/oa2r4wt 1 32
export INFLIGHT=256
for w in 1 2; do for r in 1 2 3; do
  n=ov_w${w}_run$r; step $n && continue
  fresh kkt_r4_vol; srv /root/oa2r4wt kkt_r4_vol 8061 $w > /dev/null
  FLAG=$([ $w = 2 ] && echo --w2 || echo --skip-receipt)
  (cd /root/oa2r4wt/backend && MONGO_URL=$LURL $BASEPY tools/lab/oa2r1_lab.py --base http://127.0.0.1:8061 --db kkt_r4_vol --out $O/$n.json $FLAG --overload-secs 60 > $O/$n.log 2>&1)
  pkill -f "port 8061"; sleep 3; cp $O/srv_8061.log $O/srv_$n.log
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', d['overload']['status'])" 2>&1) noresp=$(grep -c 'No response returned' $O/srv_$n.log)"
done; done
mongosh "$LURL/kkt_r4_vol" --quiet --eval 'db.dropDatabase()' > /dev/null
mongo_down
echo "CHAIN1 DONE $(date -u +%T)" >> $O/steps.txt
