#!/bin/bash
# 3V pocket gates (low parallelism: -n 2, suites one after the other, peak memory sampled), one after another: S8 golden (record base REV, compare working tree), tie-out, oldmodel, Q-96,
# CI build, full suite standalone. The replica-set suite is its own step afterwards: tools/run_gates_3v_rs.sh OUTDIR
# (3V-D: never at the same time as the CI build). Usage: run_gates_3v_lowpar.sh OUTDIR BASE_REV
cd /app/backend; set -a && . ./.env && set +a
O=$1; REV=${2:-HEAD}; mkdir -p $O
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done
( m=0; while true; do c=$(( $(cat /sys/fs/cgroup/memory.current) / 1048576 )); [ $c -gt $m ] && m=$c && echo $m > $O/peak_mem_mb.txt; sleep 5; done ) &  # cgroup (container) memory, not the host's
SAMPLER=$!
python tools/checksum_3p.py --stable > $O/q96_before.json 2>&1
bash tools/golden.sh record $REV > $O/golden_record.log 2>&1
bash tools/golden.sh compare > $O/golden.log 2>&1
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --drop --quiet  # A4-r1: the gate drops kkt_volume after the suite; tie out on the real volume
bash tools/run_tieout_copy.sh kkt_volume 8071 $O/tieout.log > /dev/null 2>&1
python tools/oldmodel_copy_check.py > $O/oldmodel.log 2>&1; echo "EXIT $?" >> $O/oldmodel.log
bash tools/ci_build_check.sh > $O/ci_build.log 2>&1
bash tools/served_build_check.sh > $O/served_build.log 2>&1  # 3O: every gate run proves served build == fresh build of HEAD
timeout 3000 python -m pytest tests -n 2 -p no:cacheprovider -q --tb=short -rfE > $O/full_sa.log 2>&1
echo "EXIT $?" >> $O/full_sa.log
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
echo "peak used memory MB: $(cat $O/peak_mem_mb.txt)" >> $O/full_sa.log
echo GATES DONE >> $O/full_sa.log
