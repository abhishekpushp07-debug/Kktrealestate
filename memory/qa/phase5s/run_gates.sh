#!/bin/bash
# 5S gates, one after another (nothing in parallel): S8 golden compare, tie-out, oldmodel 8/8, Q-96, full suite.
# Scratch databases the suite creates are dropped at the end (a publish copies every database).
cd /app/backend
set -a; . ./.env; set +a
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done
L=/app/memory/qa/phase5s/${1:-batch1}
mkdir -p $L
bash tools/golden.sh compare > $L/golden.log 2>&1; echo "EXIT $?" >> $L/golden.log
bash tools/run_tieout_copy.sh test_database 8071 $L/tieout.log
python tools/oldmodel_copy_check.py > $L/oldmodel.log 2>&1
DB_NAME=test_database python tools/checksum_3p.py --stable /app/memory/qa/phase5s/batch1/q96_ref_prepublish.json > $L/q96.json 2>&1
bash tools/ci_build_check.sh > $L/ci_build.log 2>&1
timeout 3000 python -m pytest tests -q -p no:cacheprovider --tb=line -rfE > $L/full.log 2>&1
echo "EXIT $?" >> $L/full.log
python - <<'EOF'
import os
from pymongo import MongoClient
c = MongoClient(os.environ["MONGO_URL"])
for n in c.list_database_names():
    if n not in ("admin", "config", "local", os.environ["DB_NAME"]):
        c.drop_database(n)
print("databases now:", sorted(c.list_database_names()))
EOF
echo GATES DONE >> $L/full.log
