#!/bin/bash
# Tie-out on a fresh copy of $1 (kkt_medium / kkt_volume) served on port $2 by code dir $4 (default: working tree). Log: $3
# KKT_JOB_SETTLE_S: leader jobs stay off — a copy must not raise due bills (data ages daily) or send reminders mid-tie-out
cd /app/backend
set -a; . ./.env; set +a
CODE=${4:-/app/backend}
DST=kkt_eq_tie
mongodump --uri "$MONGO_URL" --db $1 --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --drop --quiet --nsFrom="$1.*" --nsTo="$DST.*"
# the nightly dues run, once and before serving (the copy's data is a day or more old)
(cd $CODE && DB_NAME=$DST python -c "import asyncio; from services.dues_engine import run_dues_for_all; print('dues', asyncio.run(run_dues_for_all()))") >> $3.pre 2>&1
(cd $CODE && DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $2 > /tmp/tie_$2.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/tie_$2.log && break; sleep 2; done
DB_NAME=$DST python tools/tieout.py --base http://127.0.0.1:$2 --out /tmp/tie_$1.md > $3 2>&1
echo "EXIT $?" >> $3
pkill -f "uvicorn server:app --host 127.0.0.1 --port $2"
mongosh -quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null 2>&1
