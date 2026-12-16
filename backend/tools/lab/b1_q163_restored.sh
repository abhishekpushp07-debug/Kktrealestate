#!/bin/bash
# B1 Q-163 on a DB restored to release-2 state (kkt_volume archive): serve a copy, run tools/lab/b1_q163.py, drop it.
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O; DST=kkt_b1_r2; PORT=8077
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/b1_$PORT.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/b1_$PORT.log && break; sleep 2; done
python tools/lab/b1_q163.py --base http://127.0.0.1:$PORT --db $DST > $O/q163_restored.log 2>&1
pkill -f "port $PORT"; sleep 2; mongosh -quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null
