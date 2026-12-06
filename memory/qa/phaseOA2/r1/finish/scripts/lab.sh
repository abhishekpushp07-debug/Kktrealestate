#!/bin/bash
# oa2r1f lab env: private mongod on overlay (port 27041) + scratch server of /root/oa2wt. Source it, then call the functions.
set -a; . /app/backend/.env; set +a
PREVIEW_URL=$MONGO_URL; PREVIEW_DB=$DB_NAME
P=27041; D=/var/lib/kkt_lab/r1f; AR=/var/lib/kkt_lab/r1f_vol.archive; O=/root/oa2r1f/runs; mkdir -p $O
LURL="mongodb://127.0.0.1:$P"
mongo_up() {
  mongosh --port $P --quiet --eval 1 > /dev/null 2>&1 && return
  rm -rf $D; mkdir -p $D
  prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
}
vol_archive() { [ -s $AR ] || mongodump --uri="$PREVIEW_URL" --db=kkt_volume --archive=$AR --quiet; }
fresh() {  # fresh copy of kkt_volume (or $2) as $1 in the private mongod
  case "$1" in test_database|"") echo refused; exit 2;; esac
  mongosh "$LURL/$1" --quiet --eval 'db.dropDatabase()' > /dev/null
  mongorestore --uri="$LURL" --archive=$AR --quiet --drop --nsFrom="kkt_volume.*" --nsTo="$1.*"
}
srv() {  # srv DB PORT [W]; logs $O/srv_PORT.log
  case "$1" in test_database|"") echo refused; exit 2;; esac
  pkill -f "port $2" ; sleep 1
  ( cd /root/oa2wt/backend && MONGO_URL=$LURL DB_NAME=$1 KKT_PREVIEW_DB=$1 MONGO_MAX_POOL=20 API_MAX_INFLIGHT=${INFLIGHT:-256} \
    LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
    PYTHONDONTWRITEBYTECODE=1 nohup /root/.venv/bin/uvicorn ${APP:-server:app} --host 127.0.0.1 --port $2 --workers ${3:-1} > $O/srv_$2.log 2>&1 & )
  for i in $(seq 120); do curl -sf localhost:$2/api/health > /dev/null && break; sleep 2; done
  for i in $(seq 200); do grep -q -E "background tasks complete|skipping migrations here" $O/srv_$2.log && break; sleep 3; done; echo up $2
}
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $O/steps.txt; }
