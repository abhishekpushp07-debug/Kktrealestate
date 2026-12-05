#!/bin/bash
# 3S gates: affected files standalone + replica set, one full standalone suite (real-storage guard on), tieout, bundle.
cd /app/backend
set -a && . ./.env && set +a
O=/app/memory/qa/phase3s
FILES="tests/test_phase3s_storage.py tests/test_storage_deadline.py tests/test_phase_j4_files.py tests/test_upload_storage_errors.py tests/test_project_photos.py tests/test_project_cover.py tests/test_phase_z2_kyc.py tests/test_ops.py tests/test_phase_k_ops.py tests/test_phase3ir.py tests/test_phase3j_iter21.py tests/test_phase3j_fresh.py tests/test_refresh_keeps_setup.py tests/test_seed_future_stamps.py tests/test_static_gates.py tests/test_phase3j_cost_gate.py"
echo "start $(date -u +%T)" > $O/gates.log
timeout 2400 python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/affected_sa.log 2>&1
echo "affected_sa exit $?" >> $O/gates.log
pkill -f "port 8021"
P=27019; D=/tmp/kkt_rs_3s
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri=mongodb://localhost:27017 --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 2400 \
  python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/affected_rs.log 2>&1
echo "affected_rs exit $?" >> $O/gates.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
timeout 5400 python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/full_sa.log 2>&1
echo "full_sa exit $?" >> $O/gates.log
pkill -f "port 8021"
python tools/tieout.py --base http://localhost:8001 --out $O/tieout_preview.md > $O/tieout_preview.log 2>&1
echo "tieout exit $?" >> $O/gates.log
(cd /app/frontend && yarn preview:build > $O/build.log 2>&1); echo "build exit $?" >> $O/gates.log
bash /app/memory/qa/check_served_bundle.sh > $O/served.log 2>&1; echo "served exit $?" >> $O/gates.log
echo "end $(date -u +%T)" >> $O/gates.log
