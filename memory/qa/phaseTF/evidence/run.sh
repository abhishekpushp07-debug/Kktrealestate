#!/bin/bash
# TF wrap-up JRN-722: tests on main (/app, test files = cd3112c) on a lab DB copy (kkt_oa2_src -> kkt_tf_src) in a PRIVATE mongod on overlay
# (keeps the shared /app disk and the preview Mongo's connections untouched). Usage: suites.sh sa|rs [extra pytest args]
MODE=$1; shift; O=/root/tf/ctl/$RUN; mkdir -p $O
cd $TREE/backend; set -a && . ./.env && set +a
SRCURL=$MONGO_URL; SRC=kkt_tf_src; TDB=kkt_tf_test
case "$SRC $TDB" in *test_database*) echo refused; exit 2;; esac
P=$([ "$MODE" = rs ] && echo 27053 || echo 27052); D=/var/lib/kkt_lab/tfw_$MODE; rm -rf $D; mkdir -p $D
if [ "$MODE" = rs ]; then
  prlimit --nofile=1048576:1048576 mongod --replSet rstfw --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  mongosh --port $P --quiet --eval 'rs.initiate({_id:"rstfw",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
  for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
  URL="mongodb://127.0.0.1:$P/?replicaSet=rstfw"; EXTRA=(KKT_TXN_STRICT=1)
else
  prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  URL="mongodb://127.0.0.1:$P"; EXTRA=()
fi
mongodump --uri="$SRCURL" --db=kkt_oa2_src --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="kkt_oa2_src.*" --nsTo="$SRC.*"
mongosh "$URL" --quiet --eval "print('copy', db.getSiblingDB('$SRC').bookings.countDocuments({}))" | tee $O/copy.txt
F=${FILES:?set FILES}
env MONGO_URL="$URL" DB_NAME=$SRC KKT_PREVIEW_DB=$SRC KKT_TEST_DB=$TDB KKT_TEST_PORT=8091 PYTHONDONTWRITEBYTECODE=1 "${EXTRA[@]}" \
  timeout 3600 /root/.venv/bin/python -m pytest $F -n 1 -p no:cacheprovider -q --tb=short -rfE "$@" > $O/suite.log 2>&1
echo "EXIT $?" >> $O/suite.log
grep -E "^(FAILED|ERROR)|passed|failed|EXIT" $O/suite.log | tail -20 > $O/result.txt
pkill -f "port 8091"; pkill -f "port 9167"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D
find $TREE/backend -name .ruff_cache -prune -exec rm -rf {} + 2>/dev/null

echo done > $O/done
