#!/bin/bash
# OA2-r5 lab env (copy of /root/ka/lab.sh): private mongod 27114 + scratch servers on the preview python (uvicorn 0.27.1).
# srv TREE DB PORT [W]: the ka tree runs on the ka venv (uvicorn 0.27.1), any other tree on /root/.venv (0.25.0); auto http, default keep-alive.
set -a; . /app/backend/.env; set +a
PREVIEW_URL=$MONGO_URL
KAPY=/var/lib/kkt_lab/ka_venv/bin/python; BASEPY=/root/.venv/bin/python
P=27114; D=/var/lib/kkt_lab/r8_mongo; AR=/root/kkt_db_backups/kkt_volume.archive.gz; O=/root/r8/lab/runs; mkdir -p $O
LURL="mongodb://127.0.0.1:$P"
mongo_up() {
  mongosh --port $P --quiet --eval 1 > /dev/null 2>&1 && return
  rm -rf $D; mkdir -p $D
  prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
}
mongo_down() { mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' > /dev/null 2>&1; sleep 2; rm -rf $D; }
fresh() {  # fresh copy of kkt_volume as $1 in the private mongod
  case "$1" in test_database|"") echo refused; exit 2;; esac
  mongosh "$LURL/$1" --quiet --eval 'db.dropDatabase()' > /dev/null
  mongorestore --uri="$LURL" --gzip --archive=$AR --quiet --drop --nsFrom="kkt_volume.*" --nsTo="$1.*"
}
pyfor() { [ "$(realpath $1)" = /root/kawt ] && echo $KAPY || echo $BASEPY; }
srv() {  # srv TREE DB PORT [W]; logs $O/srv_PORT.log
  case "$2" in test_database|"") echo refused; exit 2;; esac
  pkill -f "port $3" ; sleep 1
  local py i; py=$(pyfor $1)
  echo "srv $1 -> $py uvicorn $($py -c 'import uvicorn;print(uvicorn.__version__)') workers ${4:-1}" > $O/srv_$3.ver
  ( cd $1/backend && MONGO_URL=$LURL DB_NAME=$2 KKT_PREVIEW_DB=$2 MONGO_MAX_POOL=20 API_MAX_INFLIGHT=${INFLIGHT:-256} \
    LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
    PYTHONDONTWRITEBYTECODE=1 nohup $py -m uvicorn server:app --host 127.0.0.1 --port $3 --workers ${4:-1} > $O/srv_$3.log 2>&1 & )
  for i in $(seq 120); do curl -sf localhost:$3/api/health > /dev/null && break; sleep 2; done
  for i in $(seq 200); do grep -q -E "background tasks complete|skipping migrations here" $O/srv_$3.log && break; sleep 3; done; echo up $3
}
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $O/steps.txt; }
