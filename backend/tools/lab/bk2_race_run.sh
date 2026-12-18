#!/bin/bash
# phase-bk2: one race-lab run on a fresh scratch copy. Usage: bk2_race_run.sh TREE MODE(sa|rs) NAME PORT OUT [BURSTS]
TREE=$1; M=$2; DB=kkt_bk2_$3; PORT=$4; OUT=$5
set -a; . /app/backend/.env; set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local KKT_LAB_TMP=/var/lib/kkt_lab
if [ $M = rs ]; then
  bash /root/bk2_rs.sh kkt_bk2_src $DB > /dev/null
  export MONGO_URL="mongodb://127.0.0.1:27029/?replicaSet=rsbk"
else
  mongodump --uri="$MONGO_URL" --db=kkt_bk2_src --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop \
    --nsFrom="kkt_bk2_src.*" --nsTo="$DB.*"
fi
bash /root/bk2_srv.sh $TREE $DB $PORT "$MONGO_URL" > /dev/null
cd /root/bk2wt/backend
timeout 3000 /root/.venv/bin/python tools/lab/bk2_race_lab.py --base http://127.0.0.1:$PORT --db $DB \
  --who TS7101:9876571001:582913 --who TS7202:9876572002:582913 --bursts ${6:-10} --out $OUT
RC=$?
pkill -f "port $PORT"
mongosh "$MONGO_URL" --quiet --eval "db.getSiblingDB('$DB').dropDatabase()" > /dev/null
exit $RC
