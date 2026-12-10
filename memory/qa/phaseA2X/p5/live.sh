#!/bin/bash
# live-like INV-2 P5 check: private mongod 27117, copy of kkt_r5_src as kkt_p5_live, R8 tree server on 8066
. /root/f2m/lab.sh
P=27117; D=/var/lib/kkt_lab/p5_live_mongo; LURL="mongodb://127.0.0.1:$P"; O=/root/a2x/p5; mongo_up
mongodump --uri="$PREVIEW_URL" --db=kkt_r5_src --archive --quiet | mongorestore --uri="$LURL" --archive --quiet --drop --nsFrom="kkt_r5_src.*" --nsTo="kkt_p5_live.*"
srv /var/lib/kkt_lab/wt_phase-release-8 kkt_p5_live 8066
for i in $(seq 1 60); do curl -s -o /dev/null http://127.0.0.1:8066/api/health && break; sleep 2; done
/root/.venv/bin/python $O/live_inv2.py 8066 $LURL kkt_p5_live > $O/live_inv2.json 2> $O/live_inv2.err
pkill -f "port 8066"; mongo_down
echo "LIVE DONE $(date -u +%T)" >> $O/done.txt
