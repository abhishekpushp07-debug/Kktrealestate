#!/bin/bash
# B4 restore drills (Q-184) from REAL Supabase parts (preview project, preview/ folder): a static snapshot of preview
# (5 MB parts, JRN-528) and the 1,500-booking kkt_volume copy (45 MB parts). Usage: b4_drills.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
mongodump --uri "$MONGO_URL" --db "$DB_NAME" --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --quiet \
  --nsFrom="$DB_NAME.*" --nsTo="kkt_b4_src.*" --drop
timeout 1800 python tools/lab/b4_drill.py --src kkt_b4_src --part-mb 5 > $O/drill_preview.log 2>&1; echo "exit $?" >> $O/drill_preview.log
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="kkt_b4_vol.*" --drop
timeout 2400 python tools/lab/b4_drill.py --src kkt_b4_vol > $O/drill_volume.log 2>&1; echo "exit $?" >> $O/drill_volume.log
for d in kkt_b4_src kkt_b4_vol; do mongosh --quiet "$MONGO_URL/$d" --eval 'db.dropDatabase()' > /dev/null; done
echo "B4 DRILLS DONE" >> $O/drill_volume.log
