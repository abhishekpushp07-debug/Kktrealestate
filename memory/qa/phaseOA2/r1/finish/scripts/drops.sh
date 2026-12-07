#!/bin/bash
# Dropped-call check (Q-255b with the lab edit): 3 overload runs on 1 worker, 3 on 2 workers, each on a FRESH kkt_volume copy.
. /root/oa2r1f/lab.sh
mongo_up; vol_archive
cd /root/oa2wt/backend
for w in 1 2; do for r in 1 2 3; do
  n=w${w}_run$r; step $n && continue
  fresh kkt_r1f_vol; srv kkt_r1f_vol 8061 $w > /dev/null
  FLAG=$([ $w = 2 ] && echo --w2 || echo --skip-receipt)
  MONGO_URL=$LURL PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local /root/.venv/bin/python tools/lab/oa2r1_lab.py \
    --base http://127.0.0.1:8061 --db kkt_r1f_vol --out $O/$n.json $FLAG --overload-secs 60 > $O/$n.log 2>&1
  echo "rc=$?" >> $O/$n.log
  pkill -f "port 8061"; sleep 2; cp $O/srv_8061.log $O/srv_$n.log
  mark $n "$(python3 -c "import json;d=json.load(open('$O/$n.json'));print('PASS' if d['PASS'] else 'FAIL', d['overload']['status'])" 2>&1)"
done; done
echo "DROPS DONE $(date -u +%T)" >> $O/steps.txt
