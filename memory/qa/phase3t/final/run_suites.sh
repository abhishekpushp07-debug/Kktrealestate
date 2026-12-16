#!/bin/bash
# 3T final: full suite standalone, then the full suite on a replica set (strict transactions). Nothing in parallel.
cd /app/backend; set -a && . ./.env && set +a
O=/app/memory/qa/phase3t/final
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done
timeout 3000 python -m pytest tests -n 4 -p no:cacheprovider -q --tb=short -rfE > $O/full_sa.log 2>&1
echo "EXIT $?" >> $O/full_sa.log
pkill -f "port 8021"; sleep 2
P=27019; D=/tmp/kkt_rs_3t
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri="$MONGO_URL" --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 3600 \
  python -m pytest tests -n 4 -p no:cacheprovider -q --tb=short -rfE > $O/full_rs.log 2>&1
echo "EXIT $?" >> $O/full_rs.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
python - <<'EOF'
import os
from pymongo import MongoClient
c = MongoClient(os.environ["MONGO_URL"])
for n in c.list_database_names():
    if n not in ("admin", "config", "local", os.environ["DB_NAME"], "kkt_medium", "kkt_volume"):
        c.drop_database(n)
print("databases now:", sorted(c.list_database_names()))
EOF
echo SUITES DONE >> $O/full_rs.log
