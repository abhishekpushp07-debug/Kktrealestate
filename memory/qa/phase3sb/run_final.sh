#!/bin/bash
# After the numbering fix: equivalence medium re-run (keep the diff), full standalone suite, affected files in replica-set
# mode, tieout. One heavy step at a time; stops if /app < 1.5 GB free.
cd /app/backend; set -a && . ./.env && set +a
O=/app/memory/qa/phase3sb
disk() { [ "$(df --output=avail -B1 /app | tail -1)" -gt 1610612736 ] || { echo "STOP: /app < 1.5 GB free" >> $O/final.log; exit 3; }; }
echo "start $(date -u +%T)" > $O/final.log
disk
EQ_LOG=$O/eq_kkt_medium_2.log bash tools/run_equivalence_db.sh ecac28c auto auto kkt_medium
cp /tmp/eq_old.json $O/eq_medium_old.json; cp /tmp/eq_new.json $O/eq_medium_new.json
echo "eq_medium: $(grep -E 'DIFF' $O/eq_kkt_medium_2.log | tr '\n' ' ')" >> $O/final.log
disk
timeout 5400 python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE -o faulthandler_timeout=420 > $O/full_sa_2.log 2>&1
echo "full_sa exit $?" >> $O/final.log
pkill -f "port 8021"
disk
FILES="tests/test_receipt_gapfree.py tests/test_phaseR0.py tests/test_phaseR0_fixes.py tests/test_phase3sb.py tests/test_phase3s_storage.py tests/test_phase_j4_files.py tests/test_phase_z2_kyc.py tests/test_upload_storage_errors.py tests/test_story_logic.py tests/test_phase3j_iter21.py tests/test_phase_k_p0.py"
P=27019; D=/tmp/kkt_rs_3sb
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri=mongodb://localhost:27017 --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 2400 \
  python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/affected_rs_2.log 2>&1
echo "affected_rs exit $?" >> $O/final.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
python tools/tieout.py --base http://localhost:8001 --out $O/tieout_preview_2.md > $O/tieout_preview_2.log 2>&1
echo "tieout exit $?" >> $O/final.log
echo "end $(date -u +%T)" >> $O/final.log
