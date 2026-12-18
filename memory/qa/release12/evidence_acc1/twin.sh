#!/bin/bash
N=/root/acc1wt; B=$N/memory/qa/phaseBKALIFE/lab/bka3a_srv.sh; O=/root/a1
for side in old new; do
  T=/app; [ $side = new ] && T=$N
  RS=1 bash $B copy > $O/tw_up_$side.log 2>&1; bash $B srv server 8092 $T >> $O/tw_up_$side.log 2>&1
  (cd $N/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_bka3a_lab LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local && /root/.venv/bin/python tools/lab/acc1_twin.py --base http://127.0.0.1:8092 --db kkt_bka3a_lab --out $O/twin_$side.json > $O/twin_$side.txt 2>&1)
done
pkill -f "uvicorn.*port 8092"
python3 -c "
import json;a,b=(json.load(open('/root/a1/twin_%s.json'%s)) for s in ('old','new'))
d=[k for k in a if json.dumps(a[k],sort_keys=True)!=json.dumps(b[k],sort_keys=True)]
print(json.dumps({'calls':a['calls'],'differ':d,'PASS':not d}))" > $O/twin_cmp.json
