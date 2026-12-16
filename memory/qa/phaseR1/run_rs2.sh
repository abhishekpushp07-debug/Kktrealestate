cd /app/backend; set -a && . ./.env && set +a
O=/app/memory/qa/phaseR1
FILES="tests/test_phase_r1.py tests/test_construction_photo_link.py tests/test_receipt_gapfree.py tests/test_phase3sb.py tests/test_phase_i_reports.py tests/test_reports_contract.py"
P=27019; D=/tmp/kkt_rs_r1
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri=mongodb://localhost:27017 --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 2400 \
  python -m pytest $FILES -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/affected_rs_2.log 2>&1
echo "affected_rs_2 exit $? · $(tail -1 $O/affected_rs_2.log)" >> $O/gates.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
echo "end $(date -u +%T)" >> $O/gates.log
