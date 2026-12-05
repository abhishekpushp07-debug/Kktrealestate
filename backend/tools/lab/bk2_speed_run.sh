#!/bin/bash
# phase-bk2 Q-232: 3 interleaved speed runs, Release 7 vs BK2, each on fresh prepared scratch copies. Usage: bk2_speed_run.sh OUTDIR
O=$1; mkdir -p $O
set -a; . /app/backend/.env; set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local KKT_LAB_TMP=/var/lib/kkt_lab
R7=/var/lib/kkt_lab/wt_phase-release-7; BK2=/root/bk2wt
cd $BK2/backend
for i in 1 2 3; do
  [ -f $O/speed$i.json ] && continue
  for X in a b; do
    mongodump --uri="$MONGO_URL" --db=kkt_bk2_src --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop \
      --nsFrom="kkt_bk2_src.*" --nsTo="kkt_bk2_sp_$X.*"
  done
  bash /root/bk2_srv.sh $R7 kkt_bk2_sp_a 8046 > /dev/null; bash /root/bk2_srv.sh $BK2 kkt_bk2_sp_b 8047 > /dev/null
  for X in a b; do P=8046; [ $X = b ] && P=8047
    timeout 1200 python tools/lab/bk2_race_lab.py --base http://127.0.0.1:$P --db kkt_bk2_sp_$X --who TS7101:9876571001:582913 \
      --bursts 1 --out $O/prep${i}_$X.json > $O/prep${i}_$X.log 2>&1
  done
  timeout 1800 python tools/lab/bk2_speed_ab.py --a http://127.0.0.1:8046 --adb kkt_bk2_sp_a --b http://127.0.0.1:8047 \
    --bdb kkt_bk2_sp_b --who TS7101:9876571001:582913 --rounds 60 --out $O/speed$i.json > $O/speed$i.log 2>&1
  pkill -f "port 8046"; pkill -f "port 8047"
  for X in a b; do mongosh "$MONGO_URL" --quiet --eval "db.getSiblingDB('kkt_bk2_sp_$X').dropDatabase()" > /dev/null; done
  echo "speed$i $(date -u +%T)" >> $O/steps.txt
done
