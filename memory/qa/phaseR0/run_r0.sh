#!/bin/bash
# R0 gates: affected files standalone + replica set, one full standalone suite (real-storage guard on), tieout, bundle.
cd /app/backend
set -a && . ./.env && set +a
O=/app/memory/qa/phaseR0
FILES="tests/test_phaseR0.py tests/test_follow_up_one_definition.py tests/test_business_day.py tests/test_e8_undo_api.py tests/test_phase3f_engine.py tests/test_phase_2.py tests/test_phase_4_full.py tests/test_phase_i_reports.py tests/test_phaseR0_fixes.py tests/test_permission_matrix.py tests/test_openapi_snapshot.py tests/test_format_gate.py tests/test_business_day_guard.py tests/test_browser_controls_gate.py tests/test_phase_s2_wording.py tests/test_error_registry.py tests/test_audit_history.py tests/test_price_truth.py tests/test_p5_wording.py tests/test_p5_rendered.py tests/test_phase_5.py tests/test_phase3s_storage.py tests/test_phase_j4_files.py tests/test_upload_storage_errors.py tests/test_phase3j_iter21.py tests/test_phase3j_fresh.py tests/test_refresh_keeps_setup.py tests/test_static_gates.py tests/test_phase3j_cost_gate.py tests/test_ops.py"
echo "start $(date -u +%T)" > $O/gates.log
if [ -z "$SKIP_AFFECTED" ]; then
timeout 2400 python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/affected_sa.log 2>&1
echo "affected_sa exit $?" >> $O/gates.log
pkill -f "port 8021"
P=27019; D=/tmp/kkt_rs_r0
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
fi
[ -z "$SKIP_FULL" ] && timeout 5400 python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE -o faulthandler_timeout=420 --durations=15 > $O/full_sa.log 2>&1 && echo "full_sa exit $?" >> $O/gates.log
pkill -f "port 8021"
python tools/tieout.py --base http://localhost:8001 --out $O/tieout_preview.md > $O/tieout_preview.log 2>&1
echo "tieout exit $?" >> $O/gates.log
(cd /app/frontend && yarn preview:build > $O/build.log 2>&1); echo "build exit $?" >> $O/gates.log
bash /app/memory/qa/check_served_bundle.sh > $O/served.log 2>&1; echo "served exit $?" >> $O/gates.log
echo "end $(date -u +%T)" >> $O/gates.log
