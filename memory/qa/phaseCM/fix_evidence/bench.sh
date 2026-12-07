#!/bin/bash
# Q-284 flush timing: private standalone mongod, fresh kkt_oa2_src copy, main vs cm interleaved, 4 rounds x 50
O=/root/cm/fix/bench; P=27077; D=/var/lib/kkt_lab/cm_bench; rm -rf $D; mkdir -p $D $O
cd /app/backend; set -a && . ./.env && set +a; SRCURL=$MONGO_URL
mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
URL="mongodb://127.0.0.1:$P"
mongodump --uri="$SRCURL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="kkt_cm_bench.*"
for r in 1 2 3 4; do
  for side in main cm cmowners; do
    case $side in main) T=/app; M=ctx;; cm) T=/root/cmwt; M=ctx;; cmowners) T=/root/cmwt; M=owners;; esac
    (cd $T/backend && env MONGO_URL="$URL" DB_NAME=kkt_cm_bench PYTHONDONTWRITEBYTECODE=1 /root/.venv/bin/python /root/cm/fix/bench.py $T $O/${side}_$r.json $M 50 >> $O/bench.log 2>&1)
  done
done
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D; touch $O/done
