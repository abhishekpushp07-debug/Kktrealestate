#!/bin/bash
# OA2-r4 isolation proof on a lab copy: iso.sh NAME TREE -> /root/mg/iso_NAME/ (private mongod 27104, kkt_oa2_src copy, server on 8035 = preview python)
N=$1; TREE=$2; O=/root/oa2r4/iso_$N; mkdir -p $O
cd /app/backend; set -a && . ./.env && set +a; SRCURL=$MONGO_URL
P=27115; D=/var/lib/kkt_lab/r4_iso; rm -rf $D; mkdir -p $D
mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
URL="mongodb://127.0.0.1:$P"
mongodump --uri="$SRCURL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="kkt_r4_iso.*"
bash /root/bk2_srv.sh $TREE kkt_r4_iso 8035 "$URL" > $O/srv.txt
(cd $TREE/backend && MONGO_URL="$URL" DB_NAME=kkt_r4_iso timeout 3600 /root/.venv/bin/python tools/isolation_proof.py --base http://127.0.0.1:8035 --db kkt_r4_iso \
  --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1; echo "EXIT $?" >> $O/proof.log)
cp /var/lib/kkt_lab/bk2_srv_8035.log $O/server.log 2>/dev/null; pkill -f "port 8035"; sleep 2
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D
tail -3 $O/proof.log; touch $O/done
