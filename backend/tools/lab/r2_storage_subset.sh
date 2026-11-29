#!/bin/bash
# Release-2 fix 1 proof: every 3V / 3SB storage test file, in suite order, -n 1, standalone then replica-set strict.
# Usage: tools/lab/r2_storage_subset.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
F="tests/test_phase3sb.py tests/test_phase3sb_perf.py tests/test_phase3sb_review.py tests/test_phase3v_a.py tests/test_phase3v_b.py tests/test_phase3v_c.py tests/test_phase3v_d.py tests/test_phase3v_d_r1.py tests/test_round3.py tests/test_sec_audit.py"
timeout 2400 python -m pytest $F -n 1 -p no:cacheprovider -q --tb=short -rfE > $O/storage_sa.log 2>&1; echo "EXIT $?" >> $O/storage_sa.log
pkill -f "port 8021"; sleep 2
P=27019; D=/tmp/rs_gate_tmp
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet --drop
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 2400 \
  python -m pytest $F -n 1 -p no:cacheprovider -q --tb=short -rfE > $O/storage_rs.log 2>&1; echo "EXIT $?" >> $O/storage_rs.log
pkill -f "port 8041"; mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; rm -rf $D
echo DONE >> $O/storage_rs.log
