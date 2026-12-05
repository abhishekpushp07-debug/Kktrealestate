#!/bin/bash
# A4 lab on a fresh copy of kkt_volume (dues run once first, jobs off): Q-153 tie-out, Q-154, Q-155 timings, Q-156 leak.
# Usage: tools/lab/a4_lab.sh OUTDIR checks|timing   (checks: copy + serve + Q-153/154/156; timing: Q-155, then teardown)
cd /app/backend
set -a; . ./.env; set +a
O=$1; mkdir -p $O; DST=kkt_eq_a4; PORT=8072; B=http://127.0.0.1:$PORT
if [ "$2" = "timing" ]; then
  DB_NAME=$DST python tools/lab/a4_timing.py $B > $O/q155_timing.log 2>&1; echo "EXIT $?" >> $O/q155_timing.log
  pkill -f "uvicorn server:app --host 127.0.0.1 --port $PORT"
  mongosh -quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null 2>&1
  exit 0
fi
# A4-r1: from the canonical archive (the gate's post-suite cleanup drops the kkt_volume database)
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop || mongodump --uri "$MONGO_URL" --db kkt_volume --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --drop --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*"
DB_NAME=$DST python -c "import asyncio; from services.dues_engine import run_dues_for_all; print('dues', asyncio.run(run_dues_for_all()))" > $O/pre.log 2>&1
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/a4_$PORT.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/a4_$PORT.log && break; sleep 2; done
DB_NAME=$DST python tools/lab/a4_tieout.py $B > $O/q153_tieout.log 2>&1; echo "EXIT $?" >> $O/q153_tieout.log
DB_NAME=$DST python tools/lab/a4_q154.py $B > $O/q154.log 2>&1; echo "EXIT $?" >> $O/q154.log
DB_NAME=$DST python tools/lab/a4_leak.py > $O/q156_leak.log 2>&1; echo "EXIT $?" >> $O/q156_leak.log
