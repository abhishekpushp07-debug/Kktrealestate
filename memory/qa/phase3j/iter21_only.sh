#!/bin/bash
# 3J iteration 21: the affected test files (iter21_files.txt) in standalone then replica-set mode. Logs iter21_{sa,rs}.log.
cd /app/backend
O=/app/memory/qa/phase3j
FILES=${ONLY:-$(cat $O/iter21_files.txt)}
timeout 2400 python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/iter21_${TAG:-x}_sa.log 2>&1
echo "SADONE $?" >> $O/iter21_${TAG:-x}_sa.log
pkill -f "port 8021"
P=27019; D=/tmp/kkt_rs_iter21
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri=mongodb://localhost:27017 --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 2400 \
  python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/iter21_${TAG:-x}_rs.log 2>&1
echo "RSDONE $?" >> $O/iter21_${TAG:-x}_rs.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
