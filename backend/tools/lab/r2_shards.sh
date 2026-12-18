#!/bin/bash
# Release-2: full suite in 4 deterministic shards (by sorted test-file list), -n 1, one log + result per shard.
# Resumable: a shard whose log already ends with "EXIT n" is skipped. Usage: tools/lab/r2_shards.sh sa|rs OUTDIR
cd ${KKT_TREE:-/app}/backend; set -a && . ./.env && set +a
[ -n "$KKT_SRC_DB" ] && export DB_NAME=$KKT_SRC_DB KKT_PREVIEW_DB=$KKT_SRC_DB  # a scratch copy as the snapshot source
MODE=$1; O=$2; mkdir -p $O
( m=0; [ -f $O/peak_mem_mb.txt ] && m=$(cat $O/peak_mem_mb.txt); while true; do c=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 )); [ $c -gt $m ] && m=$c && echo $m > $O/peak_mem_mb.txt; sleep 5; done ) &
SAMPLER=$!
[ -f $O/q96_before.json ] || python tools/checksum_3p.py --stable > $O/q96_before.json 2>&1
[ -f $O/files.txt ] || find tests -name "test_*.py" | sort > $O/files.txt
[ -f $O/shard_1.txt ] || split -n r/4 -d --additional-suffix=.txt $O/files.txt $O/s_ && for i in 0 1 2 3; do mv $O/s_0$i.txt $O/shard_$((i + 1)).txt; done
EXTRA=()
if [ "$MODE" = rs ]; then
  P=27019; D=${KKT_LAB_TMP:-/root/kkt_lab_tmp}/rs_gate_tmp
  if ! mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true; then
    rm -rf $D; mkdir -p $D
    mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
    mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
    for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
  fi
  # fresh copy of the preview before every shard: the test snapshot is taken from it
  EXTRA=(env KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041)
fi
for i in 1 2 3 4; do
  L=$O/shard_$i.log
  grep -q "^EXIT " $L 2>/dev/null && continue
  if [ "$MODE" = rs ]; then
    mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="mongodb://127.0.0.1:27019/?replicaSet=rs9" --archive --quiet --drop
    mongosh --port 27019 --quiet "$DB_NAME" --eval 'print("rs copy users", db.users.countDocuments({}), "admin", db.users.countDocuments({email:"admin@kkt.in"}))' > $O/shard_$i.setup.txt
  fi
  pkill -f "port 8021"; pkill -f "port 8041"; sleep 2
  "${EXTRA[@]}" timeout 3600 python -m pytest $(cat $O/shard_$i.txt) -n 1 -p no:cacheprovider -q --tb=short -rfE > $L 2>&1
  echo "EXIT $?" >> $L
  grep -E "^(FAILED|ERROR)|passed|failed" $L | tail -12 > $O/shard_$i.result.txt
done
pkill -f "port 8041"; pkill -f "port 8021"
if [ "$MODE" = rs ]; then mongosh --port 27019 --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; rm -rf ${KKT_LAB_TMP:-/root/kkt_lab_tmp}/rs_gate_tmp; fi
python tools/checksum_3p.py --stable > $O/q96_after.json 2>&1
cmp -s $O/q96_before.json $O/q96_after.json && echo IDENTICAL >> $O/q96_after.json || echo DIFFERENT >> $O/q96_after.json
kill $SAMPLER 2>/dev/null
echo "peak used memory MB: $(cat $O/peak_mem_mb.txt)" > $O/done.txt
