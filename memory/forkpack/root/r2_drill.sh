#!/bin/bash
# R2: deterministic booking-save race on a throwaway replica set (strict transactions). before = R1 commit, after = tree
cd /app/backend; set -a && . ./.env && set +a; export LOGIN_RATE_LIMIT_BYPASS_TOKEN=r2-drill-local
P=27021; D=/root/r2_rs; OUT=${OUT:-/root/kkt_qa_archive/phase-a2/r2}; mkdir -p $OUT
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D; mkdir -p $D
mongod --replSet rs8 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs8",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
RS="mongodb://127.0.0.1:$P/?replicaSet=rs8"
[ -d /root/r2_before ] || git -C /app worktree add -f /root/r2_before dbdffdf > /dev/null 2>&1
cp .env /root/r2_before/backend/.env
for arm in ${ARMS:-before after}; do
  dir=/app/backend; [ $arm = before ] && dir=/root/r2_before/backend
  for round in $(seq 1 ${ROUNDS:-3}); do
    mongosh "$RS" --quiet --eval 'db.getSiblingDB("r2db").dropDatabase()' > /dev/null
    mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="$RS" --archive --nsFrom="$DB_NAME.*" --nsTo="r2db.*" --quiet
    (cd $dir && KKT_TXN_STRICT=1 MONGO_URL="$RS" DB_NAME=r2db BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false KKT_NO_SCHEDULER=1 \
      nohup python -m uvicorn server:app --host 127.0.0.1 --port 8077 > $OUT/server_${arm}_$round.log 2>&1 &)
    for i in $(seq 1 120); do curl -s localhost:8077/api/ready | grep -q '"ready":true' && break; sleep 2; done
    python -m tools.lab.save_race http://127.0.0.1:8077 ${N:-20} $OUT/${arm}_$round.json
    sleep 2; python -m tools.lab.save_race_check "$RS" r2db $OUT/${arm}_$round.json > $OUT/${arm}_${round}_check.json
    pkill -f "port 8077"; sleep ${GAP:-3}
  done
done
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; rm -rf $D
echo R2 DONE
