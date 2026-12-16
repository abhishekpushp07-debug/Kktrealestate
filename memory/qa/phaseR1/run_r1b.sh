#!/bin/bash
# R1 round 2 gates: full standalone (incl. browser screen tests) → affected files replica-set strict → idle timing gate.
cd /app/backend; set -a && . ./.env && set +a
O=/app/memory/qa/phaseR1
disk() { [ "$(df --output=avail -B1 /app | tail -1)" -gt 1610612736 ] || { echo "STOP: /app < 1.5 GB free" >> $O/gates5.log; exit 3; }; }
pkill -f tools/fake_supabase.py; sleep 1
echo "start $(date -u +%T)" > $O/gates5.log
disk
timeout 5400 python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE -o faulthandler_timeout=420 > $O/full_sa_5.log 2>&1
echo "full_sa exit $? · $(tail -1 $O/full_sa_5.log)" >> $O/gates5.log
pkill -f "port 8021"
disk
FILES="tests/test_phase_r1.py tests/test_construction_photo_link.py tests/test_receipt_gapfree.py tests/test_phase3sb.py tests/test_phase_i_reports.py tests/test_reports_contract.py tests/test_r1_screens.py"
P=27019; D=/tmp/kkt_rs_r1
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri=mongodb://localhost:27017 --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 2400 \
  python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/affected_rs_6.log 2>&1
echo "affected_rs exit $? · $(tail -1 $O/affected_rs_6.log)" >> $O/gates5.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
R1_PERF=1 timeout 600 python -m pytest tests/test_phase_r1.py -k 300ms -n 0 -p no:cacheprovider -q > $O/perf_gate.log 2>&1
echo "timing gate exit $? · $(tail -1 $O/perf_gate.log)" >> $O/gates5.log
echo "end $(date -u +%T)" >> $O/gates5.log
