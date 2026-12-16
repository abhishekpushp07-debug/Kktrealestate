#!/bin/bash
# OA-DR lab: lab_up.sh small|volume  → a private mongod 27121 with a fresh copy as kkt_oadr_lab + the oadr tree on 8061.
# lab_down.sh = lab_up.sh down. Scratch copies only (the preview Mongo is read once, for the live-like copy).
T=/root/oadrwt; P=27121; PORT=8061; D=/var/lib/kkt_lab/oadr_mongo; mkdir -p /var/lib/kkt_lab
cd $T/backend && set -a && . /app/backend/.env && set +a
PREVIEW_URL=$MONGO_URL
down() { pkill -f "port $PORT"; mongosh --port $P --quiet --eval "db.adminCommand({shutdown:1})" >/dev/null 2>&1; sleep 2; rm -rf $D; }
down
[ "$1" = down ] && { echo down; exit 0; }
mkdir -p $D
prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log >/dev/null
if [ "$1" = volume ]; then
  mongorestore --uri=mongodb://127.0.0.1:$P --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="kkt_oadr_lab.*" --drop
else
  mongodump --uri="$PREVIEW_URL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri=mongodb://127.0.0.1:$P --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="kkt_oadr_lab.*"
fi
env DB_NAME=kkt_oadr_lab KKT_PREVIEW_DB=kkt_oadr_lab KKT_SRC_DB=kkt_oadr_lab KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
  bash /root/bk2_srv.sh $T kkt_oadr_lab $PORT mongodb://127.0.0.1:$P > /dev/null
for i in $(seq 200); do grep -q "background tasks complete" /var/lib/kkt_lab/bk2_srv_$PORT.log && break; sleep 3; done
echo "up $1 $(curl -s localhost:$PORT/api/health | head -c 120)"
