#!/bin/bash
# 3V pocket gates (low parallelism: -n 2, suites one after the other, peak memory sampled), one after another: S8 golden (record base REV, compare working tree), tie-out, oldmodel, Q-96,
# CI build, full suite standalone, full suite on a replica set. Usage: run_gates.sh OUTDIR BASE_REV
cd /app/backend; set -a && . ./.env && set +a
O=$1; REV=${2:-HEAD}; mkdir -p $O
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done
( while true; do awk '/MemTotal/{t=$2}/MemAvailable/{a=$2}END{print int((t-a)/1024)}' /proc/meminfo; sleep 5; done | awk -v f=$O/peak_mem_mb.txt '{if($1>m){m=$1; print m > f; close(f)}}' ) &
SAMPLER=$!
python tools/checksum_3p.py --stable > $O/q96_before.json 2>&1
bash tools/golden.sh record $REV > $O/golden_record.log 2>&1
bash tools/golden.sh compare > $O/golden.log 2>&1
bash tools/run_tieout_copy.sh kkt_volume 8071 $O/tieout.log > /dev/null 2>&1
python tools/oldmodel_copy_check.py > $O/oldmodel.log 2>&1; echo "EXIT $?" >> $O/oldmodel.log
bash tools/ci_build_check.sh > $O/ci_build.log 2>&1
timeout 3000 python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/full_sa.log 2>&1
echo "EXIT $?" >> $O/full_sa.log
pkill -f "port 8021"; sleep 2
P=27019; D=/app/.rs_gate_tmp
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2
rm -rf $D; mkdir -p $D
mongod --replSet rs9 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs9",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null
for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
mongodump --uri="$MONGO_URL" --db=test_database --archive --quiet | \
  mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rs9" --archive --quiet
KKT_TXN_STRICT=1 MONGO_URL="mongodb://127.0.0.1:$P/?replicaSet=rs9" KKT_TEST_PORT=8041 timeout 3600 \
  python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/full_rs.log 2>&1
echo "EXIT $?" >> $O/full_rs.log
pkill -f "port 8041"
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1
rm -rf $D
python tools/checksum_3p.py --stable > $O/q96_after.json 2>&1
cmp -s $O/q96_before.json $O/q96_after.json && echo IDENTICAL >> $O/q96_after.json || echo DIFFERENT >> $O/q96_after.json
python - <<'EOF'
import os
from pymongo import MongoClient
c = MongoClient(os.environ["MONGO_URL"])
for n in c.list_database_names():
    if n not in ("admin", "config", "local", os.environ["DB_NAME"]):
        c.drop_database(n)
print("databases now:", sorted(c.list_database_names()))
EOF
kill $SAMPLER 2>/dev/null; pkill -P $SAMPLER 2>/dev/null
echo "peak used memory MB: $(cat $O/peak_mem_mb.txt)" >> $O/full_rs.log
echo GATES DONE >> $O/full_rs.log
