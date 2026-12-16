#!/bin/bash
# MC1d: booking-save race (40 / 50 concurrent saves = N 20 / 25 bookings + as many receipts, × ROUNDS) + receipt-number race on a throwaway replica set (strict txns), observe vs enforce
cd /app/backend; set -a && . ./.env && set +a; export LOGIN_RATE_LIMIT_BYPASS_TOKEN=mc1d-drill-local
P=27022; D=/root/mc1d_rs; OUT=${OUT:-/root/kkt_qa_archive/phase-mc1d/race}; mkdir -p $OUT
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D; mkdir -p $D
mongod --replSet rs10 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs10",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
RS="mongodb://127.0.0.1:$P/?replicaSet=rs10"
export KKT_STORAGE_URL=$(python -c "from tools import fake_storage; print(fake_storage.ensure())") KKT_STORAGE_GUARD=1
drain() { local i; for i in $(seq 1 90); do [ "$(ss -tan state time-wait | wc -l)" -lt 200 ] && return; sleep 2; done; }  # 1024 local ports here
fresh() {
  mongosh "$RS" --quiet --eval 'db.getSiblingDB("mc1race").dropDatabase()' > /dev/null
  mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="$RS" --archive --nsFrom="$DB_NAME.*" --nsTo="mc1race.*" --quiet
  [ $1 = observe ] && mongosh "$RS" --quiet --eval 'db.getSiblingDB("mc1race").scope_modes.updateMany({}, {$set:{mode:"observe"}})' > /dev/null
}
up() {  # arm, ports...
  local enf=auto; [ $1 = observe ] && enf=off; local arm=$1; shift
  for p in "$@"; do
    (KKT_TXN_STRICT=1 MC1_ENFORCE=$enf MONGO_URL="$RS" DB_NAME=mc1race BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false KKT_NO_SCHEDULER=1 \
      nohup python -m uvicorn server:app --host 127.0.0.1 --port $p > $OUT/server_${arm}_$p.log 2>&1 &)
  done
  for p in "$@"; do for i in $(seq 1 120); do curl -s localhost:$p/api/ready | grep -q '"ready":true' && break; sleep 2; done; done
}
for arm in observe enforce; do
  for n in 20 25; do
    for round in $(seq 1 ${ROUNDS:-3}); do
      drain; fresh $arm; up $arm 8077
      mongosh "$RS" --quiet --eval 'print("modes enforce", db.getSiblingDB("mc1race").scope_modes.countDocuments({mode:"enforce"}))' > $OUT/${arm}_${n}_${round}_modes.txt
      python -m tools.lab.save_race http://127.0.0.1:8077 $n $OUT/${arm}_${n}_$round.json
      sleep 2; python -m tools.lab.save_race_check "$RS" mc1race $OUT/${arm}_${n}_$round.json > $OUT/${arm}_${n}_${round}_check.json
      pkill -f "port 8077"; sleep 3
    done
  done
  for round in $(seq 1 ${ROUNDS:-3}); do
    drain; fresh $arm; up $arm 8077 8078
    timeout 300 python tools/receipt_race.py http://127.0.0.1:8077 http://127.0.0.1:8078 40 $OUT/receipt_${arm}_$round.json
    pkill -f "port 8077"; pkill -f "port 8078"; sleep 3
  done
done
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; rm -rf $D
echo MC1D RACE DONE
