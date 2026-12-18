#!/bin/bash
# Release-2 gate, step 1: every tie-out on kkt_volume restored from the canonical archive (sequential; nohup-safe).
# Usage: tools/lab/r2_volume_ties.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O; : "${DEMO_PASSWORD:?set DEMO_PASSWORD}"
ARCH=/root/kkt_db_backups/kkt_volume.archive.gz
mongorestore --uri "$MONGO_URL" --gzip --archive=$ARCH --drop --quiet
mongosh -quiet "$MONGO_URL/kkt_volume" --eval 'print("kkt_volume", db.bookings.countDocuments({}), "bookings", db.flats.countDocuments({}), "flats", db.leads.countDocuments({}), "leads")' > $O/volume_counts.log
# classic tie-out matrix (FIN money, collections, inventory, ...)
bash tools/run_tieout_copy.sh kkt_volume 8071 $O/tieout.log > /dev/null 2>&1
pkill -f "port 8071"; sleep 2
# PRJ Q-153 / Q-154 / Q-156 (copy, dues once, serve)
bash tools/lab/a4_lab.sh $O/prj checks > /dev/null 2>&1
pkill -f "port 8072"; sleep 2; mongosh -quiet "$MONGO_URL/kkt_eq_a4" --eval 'db.dropDatabase()' > /dev/null
# ENQ Q-157, SAL Q-160, CUS-1 per customer, on one served copy
DST=kkt_eq_r2; PORT=8075; B=http://127.0.0.1:$PORT
mongorestore --uri "$MONGO_URL" --gzip --archive=$ARCH --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop
DB_NAME=$DST python -c "import asyncio; from services.dues_engine import run_dues_for_all; print('dues', asyncio.run(run_dues_for_all()))" > $O/pre.log 2>&1
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/r2_$PORT.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/r2_$PORT.log && break; sleep 2; done
python tools/lab/a5_tieout.py $B > $O/q157_enq.log 2>&1; echo "EXIT $?" >> $O/q157_enq.log
sleep 61
python tools/lab/a6_tieout.py $B > $O/q160_sal.log 2>&1; echo "EXIT $?" >> $O/q160_sal.log
sleep 61
python tools/lab/cus1_tie.py --base $B > $O/cus1_tie.log 2>&1; echo "EXIT $?" >> $O/cus1_tie.log
pkill -f "port $PORT"; sleep 2; mongosh -quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null
# FIN/CUS (Q-137) and INV (Q-151) tie-out tests, on a test copy cloned from kkt_volume
KKT_PREVIEW_DB=kkt_volume DB_NAME=kkt_volume KKT_TEST_DB=kkt_test_r2 timeout 1500 python -m pytest -q -p no:cacheprovider \
  tests/test_phase_a2_leak_tie.py tests/test_a3_inv.py::test_inv_ties_to_the_classic_reports -rfE > $O/q137_q151_pytest.log 2>&1
echo "EXIT $?" >> $O/q137_q151_pytest.log
mongosh -quiet "$MONGO_URL/kkt_test_r2" --eval 'db.dropDatabase()' > /dev/null
echo "R2 VOLUME TIES DONE" >> $O/volume_counts.log
