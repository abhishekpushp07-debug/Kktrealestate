#!/bin/bash
# private standalone mongod on overlay, fresh copy of kkt_oa2_src -> kkt_cm_repro, run repro.py, tear down
O=/root/cm/repro; P=27064; D=/var/lib/kkt_lab/cm_repro; rm -rf $D; mkdir -p $D $O
cd /app/backend; set -a && . ./.env && set +a; SRCURL=$MONGO_URL
mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
URL="mongodb://127.0.0.1:$P"
mongodump --uri="$SRCURL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="kkt_cm_repro.*"
env MONGO_URL="$URL" DB_NAME=kkt_cm_repro PYTHONPATH=/app/backend PYTHONDONTWRITEBYTECODE=1 timeout 300 /root/.venv/bin/python /root/cm/repro.py $O/repro.json > $O/repro.log 2>&1
echo "EXIT $?" >> $O/repro.log
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D
