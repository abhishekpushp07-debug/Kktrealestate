#!/bin/bash
# KA (copy of /root/tf/shards.sh, PY = ka venv): full backend suite (tests/) on a tree, 4 deterministic shards (as tools/lab/r2_shards.sh) × -n 1, in a PRIVATE mongod on
# overlay with a lab copy (SRC, default kkt_oa2_src) as the snapshot source. Resumable per shard. Usage: shards.sh TREE sa|rs OUTDIR
TREE=$1; MODE=$2; O=$3; SRC=${SRC:-kkt_oa2_src}; mkdir -p $O
cd $TREE/backend; set -a && . /app/backend/.env && set +a
PREVIEW_URL=$MONGO_URL; case "$SRC" in test_database) exit 2;; esac
P=$([ "$MODE" = rs ] && echo 27053 || echo 27052); D=/var/lib/kkt_lab/tf_$MODE; mkdir -p /var/lib/kkt_lab
if ! mongosh --port $P --quiet --eval 1 >/dev/null 2>&1; then
  rm -rf $D; mkdir -p $D
  if [ "$MODE" = rs ]; then
    prlimit --nofile=1048576:1048576 mongod --replSet rstf --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $D/mongod.log >/dev/null
    mongosh --port $P --quiet --eval 'rs.initiate({_id:"rstf",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' >/dev/null
    for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
  else
    prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $D/mongod.log >/dev/null
  fi
fi
URL=$([ "$MODE" = rs ] && echo "mongodb://127.0.0.1:$P/?replicaSet=rstf" || echo "mongodb://127.0.0.1:$P")
EXTRA=(); [ "$MODE" = rs ] && EXTRA=(KKT_TXN_STRICT=1)
[ -f $O/files.txt ] || find tests -name "test_*.py" | sort > $O/files.txt
[ -f $O/shard_1.txt ] || { split -n r/4 -d --additional-suffix=.txt $O/files.txt $O/s_ && for i in 0 1 2 3; do mv $O/s_0$i.txt $O/shard_$((i + 1)).txt; done; }
for i in 1 2 3 4; do
  # memory guard (root 2026-12-17): before a shard starts, memory.current must be <= 6.5 GiB; wait up to 10 min
  for w in $(seq 1 60); do
    cur=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 ))
    ina=$(( $(awk '$1=="inactive_file"{print $2}' /sys/fs/cgroup/memory.stat) / 1048576 ))
    [ $((cur - ina)) -le 6656 ] && break  # what can't be reclaimed: current minus inactive page cache (root 2026-12-17)
    echo "$(date -u +%FT%T) GUARD shard $i of $O waits: cur=${cur} MB inactive_file=${ina} MB unreclaimable=$((cur - ina)) MB > 6656" >> /root/memwatch.log; sleep 10
  done
  L=$O/shard_$i.log; grep -q "^EXIT " $L 2>/dev/null && continue
  [ -s $O/shard_$i.txt ] || { echo "EXIT 0 (empty shard)" > $L; : > $O/shard_$i.result.txt; continue; }
  mongodump --uri="$PREVIEW_URL" --db=$SRC --archive --quiet | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="$SRC.*" --nsTo="kkt_tf_src.*"
  pkill -f "port 8091"; sleep 2
  # stale test servers (root 2026-12-17): a SIGTERM'd uvicorn can hang on, holding memory; kill -9 what is left, then
  # the listener check: nothing may answer on 8091 before this shard starts its own server
  pkill -9 -f "uvicorn server:app --host 127.0.0.1 --port 8091"; sleep 1
  pkill -f "tools/fake_supabase.py"; sleep 1  # a fresh fake storage per shard (it keeps every object in memory); conftest starts it
  for w in $(seq 1 10); do ss -ltn | grep -q '127.0.0.1:8091 ' || break; sleep 1; done
  ss -ltn | grep -q '127.0.0.1:8091 ' && { echo "EXIT 98 (port 8091 still has a listener)" > $L; continue; }
  env MONGO_URL="$URL" DB_NAME=kkt_tf_src KKT_PREVIEW_DB=kkt_tf_src KKT_TEST_DB=kkt_tf_test KKT_TEST_PORT=8091 PYTHONDONTWRITEBYTECODE=1 "${EXTRA[@]}" \
    timeout 5400 ${PY:-/var/lib/kkt_lab/ka_venv/bin/python} -m pytest $(cat $O/shard_$i.txt) $PYARGS -n 1 -p no:cacheprovider -q --tb=short -rfE > $L 2>&1
  echo "EXIT $?" >> $L
  grep -E "^(FAILED|ERROR)|passed|failed" $L | tail -15 > $O/shard_$i.result.txt
done
pkill -f "port 8091"; pkill -f "port 9167"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $D
find $TREE/backend -name .ruff_cache -prune -exec rm -rf {} + 2>/dev/null
echo "DONE $(date -u +%T)" > $O/done.txt
