#!/bin/bash
# B2 Q-175 (+ Q-168 re-run) on the release-2 copy (kkt_volume archive): snapshot roles, boot this build on it (R1 sync runs), compare.
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O; DST=kkt_b2_r2; PORT=8076
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop
mongoexport --uri "$MONGO_URL/$DST" -c roles --jsonArray --quiet -o $O/roles_before.json
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/b2r_$PORT.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/b2r_$PORT.log && break; sleep 2; done
{ python tools/lab/b2_q175.py --db $DST --before $O/roles_before.json; echo "exit $?"; python tools/lab/b1b_q168.py --db $DST --before $O/roles_before.json; echo "exit $?"; } > $O/q175_restored.log 2>&1
pkill -f "port $PORT"; sleep 2; mongosh --quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null
