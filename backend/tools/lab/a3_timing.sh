#!/bin/bash
# A3-5 lab timings on a throwaway copy of the preview DB (kkt_a3_time on :8075). Usage: a3_timing.sh OUTFILE
cd /app/backend; set -a; . ./.env; set +a
DST=kkt_a3_time
mongodump --uri "$MONGO_URL" --db $DB_NAME --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --drop --quiet --nsFrom="$DB_NAME.*" --nsTo="$DST.*"
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port 8075 > /tmp/a3t.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/a3t.log && break; sleep 2; done
FE_BACKEND=$(grep REACT_APP_BACKEND_URL /app/frontend/.env | cut -d= -f2) timeout 1700 python tools/lab/a3_timing.py "$(grep REACT_APP_BACKEND_URL /app/frontend/.env | cut -d= -f2)" > $1 2>&1
echo "EXIT $?" >> $1
pkill -f "uvicorn server:app --host 127.0.0.1 --port 8075"
mongosh --quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null 2>&1
echo TIMING DONE >> $1
