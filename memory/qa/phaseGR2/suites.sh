#!/bin/bash
# GR2 Q-260: the stack's own tests in /root/oa2wt on a lab DB copy (kkt_oa2_src -> kkt_gr2_src) in a PRIVATE mongod on overlay
# (keeps the shared /app disk and the preview Mongo's connections untouched). Usage: suites.sh sa|rs [extra pytest args]
MODE=$1; shift; O=/root/gr2/suite_$MODE${TAG:+_$TAG}; mkdir -p $O
cd /root/oa2wt/backend; set -a && . ./.env && set +a
SRCURL=$MONGO_URL; SRC=kkt_gr2_src; TDB=kkt_gr2_test
case "$SRC $TDB" in *test_database*) echo refused; exit 2;; esac
P=$([ "$MODE" = rs ] && echo 27033 || echo 27032); D=/var/lib/kkt_lab/gr2_$MODE; rm -rf $D; mkdir -p $D
if [ "$MODE" = rs ]; then
  prlimit --nofile=1048576:1048576 mongod --replSet rsgr2 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  mongosh --port $P --quiet --eval 'rs.initiate({_id:"rsgr2",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
  for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
  URL="mongodb://127.0.0.1:$P/?replicaSet=rsgr2"; EXTRA=(KKT_TXN_STRICT=1)
else
  prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  URL="mongodb://127.0.0.1:$P"; EXTRA=()
fi
mongodump --uri="$SRCURL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="$SRC.*"
mongosh "$URL" --quiet --eval "print('copy', db.getSiblingDB('$SRC').bookings.countDocuments({}))" | tee $O/copy.txt
F=${FILES:-"tests/test_oa0_docs.py tests/test_oa1_owner_app.py tests/test_oa2_owner_app_reports.py tests/test_oa2r1_cold_gate.py tests/test_permission_matrix.py
 tests/test_phase_4.py tests/test_mc2_company.py tests/test_audit_history.py tests/test_no_hardcoded_credentials.py tests/test_format_gate.py
 tests/test_openapi_snapshot.py tests/test_index_snapshot.py tests/test_mc0_scope.py tests/test_bk2_numbers.py tests/test_round3.py"}
env MONGO_URL="$URL" DB_NAME=$SRC KKT_PREVIEW_DB=$SRC KKT_TEST_DB=$TDB KKT_TEST_PORT=8091 PYTHONDONTWRITEBYTECODE=1 "${EXTRA[@]}" \
  timeout 3600 /root/.venv/bin/python -m pytest $F -n 1 -p no:cacheprovider -q --tb=short -rfE "$@" > $O/suite.log 2>&1
echo "EXIT $?" >> $O/suite.log
grep -E "^(FAILED|ERROR)|passed|failed|EXIT" $O/suite.log | tail -20 > $O/result.txt
pkill -f "port 8091"; pkill -f "port 9167"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D
find /root/oa2wt -name .ruff_cache -prune -exec rm -rf {} + 2>/dev/null
find /root/oa2wt -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null
echo done > $O/done
