#!/bin/bash
# Fix round (3SB code review + security audit + R1-a/b) closing gates: full standalone → affected files on a
# replica set (strict transactions) → R1 tie-out on preview / medium / volume → equivalence (medium) → timing gate.
cd /app/backend; set -a && . ./.env && set +a
O=/app/memory/qa/review_sec
G=$O/gates.log
disk() { [ "$(df --output=avail -B1 /app | tail -1)" -gt 1610612736 ] || { echo "STOP: /app < 1.5 GB free" >> $G; exit 3; }; }
pkill -f tools/fake_supabase.py; sleep 1
echo "start $(date -u +%T)" >> $G
disk
timeout 5400 python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE -o faulthandler_timeout=420 > $O/full_sa.log 2>&1
echo "full_sa exit $? · $(tail -1 $O/full_sa.log)" >> $G
pkill -f "port 8021"; pkill -f tools/fake_supabase.py
disk
FILES="tests/test_phase3sb.py tests/test_phase3sb_review.py tests/test_sec_audit.py tests/test_round3.py tests/test_construction_photo_link.py tests/test_phase_z2_kyc.py tests/test_phase_j4_files.py tests/test_phase_r1.py tests/test_r1_screens.py tests/test_receipt_split.py tests/test_reports_contract.py tests/test_project_cover.py tests/test_phase_5.py"
P=27019; D=/tmp/kkt_rs_sec
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri=mongodb://localhost:27017 --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 2400 \
  python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/affected_rs.log 2>&1
echo "affected_rs exit $? · $(tail -1 $O/affected_rs.log)" >> $G
pkill -f "port 8041"; pkill -f tools/fake_supabase.py
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
disk
for DB in test_database kkt_medium kkt_volume; do
  R1_BASE=http://localhost timeout 900 python -m tools.r1_tieout --db $DB > $O/tieout_$DB.log 2>&1
  echo "tieout $DB exit $? · $(tail -1 $O/tieout_$DB.log | cut -c1-160)" >> $G
done
disk
[ -n "$SKIP_EQ" ] || EQ_LOG=$O/eq_kkt_medium.log timeout 3000 bash tools/run_equivalence_db.sh edf0524 auto auto kkt_medium
[ -n "$SKIP_EQ" ] || echo "equivalence kkt_medium: $(grep -E 'DIFF EXIT|differences|identical' $O/eq_kkt_medium.log | tr '\n' ' ')" >> $G
R1_PERF=1 timeout 600 python -m pytest tests/test_phase_r1.py -k 300ms -n 0 -p no:cacheprovider -q > $O/perf_gate.log 2>&1
echo "timing gate exit $? · $(tail -1 $O/perf_gate.log)" >> $G
echo "end $(date -u +%T)" >> $G
