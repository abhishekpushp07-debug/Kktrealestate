#!/bin/bash
# SPD1 prep: start CODE once on the volume archive (own private mongod 27141, 0.5 GB), let its start-up finish, stop it,
# dump the started DB to /var/lib/kkt_lab/spd1_vol_LABEL.gz, so meter runs skip the ~15 min version-bump start.
# usage: spd1_prep.sh LABEL TREE        (resumable: skips if the dump exists)
L=$1; T=$2; K=/var/lib/kkt_lab; OUT=$K/spd1_vol_$L.gz; D=$K/spd1_prep_mongo; P=8049
[ -s $OUT ] && { echo "have $OUT"; exit 0; }
cd $T/backend && set -a && . /app/backend/.env && set +a
mongosh --port 27141 --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; rm -rf $D; mkdir -p $D
prlimit --nofile=1048576:1048576 mongod --port 27141 --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $D/mongod.log >/dev/null
export MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=spd1 KKT_ROLE=test BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 PYTHONUNBUFFERED=1
mongorestore --uri $MONGO_URL --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="spd1.*" --drop
t0=$(date +%s)
setsid /root/.venv/bin/python -m uvicorn server:app --host 127.0.0.1 --port $P > $K/spd1_prep_$L.log 2>&1 &
for i in $(seq 2400); do curl -s -m 2 localhost:$P/api/health | grep -q '"done":true' && break; sleep 1; done
echo "$L start-up $(( $(date +%s) - t0 )) s $(curl -s localhost:$P/api/health | cut -c1-160)"
sleep 30; pkill -f "port $P"; sleep 3
mongodump --uri $MONGO_URL --db spd1 --gzip --archive=$OUT --quiet && ls -la $OUT | cut -c25-
mongosh --port 27141 --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; rm -rf $D
