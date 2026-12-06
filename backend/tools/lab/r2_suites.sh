#!/bin/bash
# Release-2 gate, step 4: both full suites, one worker each (the 2-worker standalone run hit the 8 GB pod limit and the pod restarted).
# Usage: tools/lab/r2_suites.sh OUTDIR   (nohup-safe; sequential)
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
( m=0; while true; do c=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 )); [ $c -gt $m ] && m=$c && echo $m > $O/peak_mem_mb.txt; sleep 5; done ) &
SAMPLER=$!
python tools/checksum_3p.py --stable > $O/q96_before.json 2>&1
if [ -z "$SKIP_SA" ]; then
timeout 7200 python -m pytest tests -n 1 -p no:cacheprovider -q --tb=short -rfE > $O/full_sa.log 2>&1
echo "EXIT $?" >> $O/full_sa.log
fi
echo "peak used memory MB: $(cat $O/peak_mem_mb.txt)" >> $O/full_sa.log
pkill -f "port 8021"; sleep 2
P=27019; D=/tmp/rs_gate_tmp
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri="$MONGO_URL" --db=test_database --archive --quiet | mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 7200 \
  python -m pytest tests -n 1 -p no:cacheprovider -q --tb=short -rfE > $O/full_rs.log 2>&1
echo "EXIT $?" >> $O/full_rs.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
echo "peak used memory MB (both suites): $(cat $O/peak_mem_mb.txt)" >> $O/full_rs.log
python tools/checksum_3p.py --stable > $O/q96_after.json 2>&1
cmp -s $O/q96_before.json $O/q96_after.json && echo IDENTICAL >> $O/q96_after.json || echo DIFFERENT >> $O/q96_after.json
kill $SAMPLER 2>/dev/null
echo SUITES DONE >> $O/full_rs.log
