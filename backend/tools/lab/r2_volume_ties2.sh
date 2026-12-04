#!/bin/bash
mkdir -p ${KKT_LAB_TMP:-/var/lib/kkt_lab}  # lab scratch, never /tmp
# Release-2 gate, step 1b: CUS-1 per customer + FIN/CUS/INV tie tests, run against a served kkt_volume copy.
# Usage: tools/lab/r2_volume_ties2.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O; : "${DEMO_PASSWORD:?set DEMO_PASSWORD}"
ARCH=/root/kkt_db_backups/kkt_volume.archive.gz
DST=kkt_eq_r2; PORT=8075; B=http://127.0.0.1:$PORT
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
mongorestore --uri "$MONGO_URL" --gzip --archive=$ARCH --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop
DB_NAME=$DST python -c "import asyncio; from services.dues_engine import run_dues_for_all; print('dues', asyncio.run(run_dues_for_all()))" > $O/pre2.log 2>&1
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > ${KKT_LAB_TMP:-/var/lib/kkt_lab}/r2_$PORT.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" ${KKT_LAB_TMP:-/var/lib/kkt_lab}/r2_$PORT.log && break; sleep 2; done
python tools/lab/cus1_tie.py --base $B > $O/cus1_tie.log 2>&1; echo "EXIT $?" >> $O/cus1_tie.log
KKT_TEST_EXTERNAL=1 REACT_APP_BACKEND_URL=$B timeout 1500 python -m pytest -q -p no:cacheprovider \
  tests/test_phase_a2_leak_tie.py::test_tie_out_matrix_project_tower_share_type \
  tests/test_a3_inv.py::test_inv_ties_to_the_classic_reports -rfE > $O/q137_q151_pytest.log 2>&1
echo "EXIT $?" >> $O/q137_q151_pytest.log
pkill -f "port $PORT"; sleep 2; mongosh -quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null
echo "R2 VOLUME TIES 2 DONE" >> $O/volume_counts.log
