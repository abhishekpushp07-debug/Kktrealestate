#!/bin/bash
# 3I parity: collect test ids in replica-set mode (scratch RS on /tmp, preview data restored), then tear it down.
Q=/app/memory/qa/phase3i; P=27018; D=/tmp/kkt_rs_collect
rm -rf $D; mkdir -p $D
mongod --replSet rs0 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs0",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri=mongodb://localhost:27017 --db=test_database --archive --quiet | mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs0" --archive --quiet
cd /app/backend
KKT_TEST_USE_PREVIEW=1 KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs0" timeout 200 python -m pytest --collect-only -q -n 0 -p no:cacheprovider tests/ 2>&1 | grep "^tests/" | sort > $Q/collected_rs.txt
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' > /dev/null 2>&1; sleep 2; rm -rf $D
echo "$(date -u +%FT%T) collected_rs: $(grep -c '::' $Q/collected_rs.txt) ids" >> $Q/closeout.log
