#!/bin/bash
# LE1 lab: private mongod 27161 (0.5 GB) + a read-only dump copy of the preview DB, the le1 backend on :8071. usage: le1_lab.sh up|down
K=/var/lib/kkt_lab; D=$K/le1_mongo; P=8071; DB=le1lab
case $1 in
down) pkill -f "port $P"; mongosh --port 27161 --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 1; rm -rf $D ;;
up)
  mkdir -p $D
  prlimit --nofile=1048576:1048576 mongod --port 27161 --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $D/mongod.log >/dev/null
  set -a; . /app/backend/.env; set +a
  mongodump --uri "$MONGO_URL" --db "$DB_NAME" --gzip --archive=$K/le1_prev.gz --quiet
  mongorestore --uri mongodb://127.0.0.1:27161 --gzip --archive=$K/le1_prev.gz --nsFrom="$DB_NAME.*" --nsTo="$DB.*" --drop --quiet; rm -f $K/le1_prev.gz
  KKT_ROLE=test BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false SEEDER_AS_OF_ENABLED=false bash /root/le1wt/backend/tools/lab/oa2_srv.sh /root/le1wt $DB $P mongodb://127.0.0.1:27161
  for i in $(seq 200); do curl -s -m 2 localhost:$P/api/health | grep -q '"done":true' && break; sleep 1; done; curl -s localhost:$P/api/health | cut -c1-140 ;;
esac
