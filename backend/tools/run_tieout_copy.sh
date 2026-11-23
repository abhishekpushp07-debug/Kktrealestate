#!/bin/bash
# Tie-out on a fresh copy of $1 (kkt_medium / kkt_volume) served by the working tree on port $2. Log: $3
cd /app/backend
set -a; . ./.env; set +a
DST=kkt_eq_tie
mongodump --uri "$MONGO_URL" --db $1 --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --drop --quiet --nsFrom="$1.*" --nsTo="$DST.*"
DB_NAME=$DST SEEDER_AS_OF_ENABLED=false python -m uvicorn server:app --host 127.0.0.1 --port $2 > /tmp/tie_$2.log 2>&1 &
PID=$!
for i in $(seq 1 90); do curl -s -o /dev/null http://127.0.0.1:$2/api/health && break; sleep 2; done
sleep 20
DB_NAME=$DST python tools/tieout.py --base http://127.0.0.1:$2 --out /tmp/tie_$1.md > $3 2>&1
echo "EXIT $?" >> $3
kill $PID
mongosh -quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null 2>&1
