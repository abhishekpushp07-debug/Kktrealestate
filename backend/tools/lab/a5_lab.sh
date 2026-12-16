#!/bin/bash
# A5 lab: Q-157 tie-out on a preview copy (with the tscheck-a5 fixture) and on the volume copy; Q-158 timing; Q-159 scan.
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
run() {  # $1 db  $2 port  $3 tag
  (DB_NAME=$1 SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $2 > /tmp/a5_$2.log 2>&1 &)
  for i in $(seq 1 90); do curl -s -o /dev/null http://127.0.0.1:$2/api/health && break; sleep 2; done
  python tools/lab/a5_tieout.py http://127.0.0.1:$2 > $O/q157_$3.log 2>&1; echo "EXIT $?" >> $O/q157_$3.log
}
stop() { pkill -f "uvicorn server:app --host 127.0.0.1 --port $1"; sleep 2; mongosh -quiet "$MONGO_URL/$2" --eval 'db.dropDatabase()' > /dev/null 2>&1; }
mongodump --uri "$MONGO_URL" --db $DB_NAME --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --drop --quiet --nsFrom="$DB_NAME.*" --nsTo="kkt_eq_a5p.*"
run kkt_eq_a5p 8073 preview; stop 8073 kkt_eq_a5p
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="kkt_eq_a5.*" --drop
run kkt_eq_a5 8074 volume
DB_NAME=kkt_eq_a5 CODES=ENQ-1,ENQ-2,ENQ-3,ENQ-4,ENQ-5 SECTION=enq python tools/lab/a4_timing.py http://127.0.0.1:8074 > $O/q158_timing.log 2>&1; echo "EXIT $?" >> $O/q158_timing.log
stop 8074 kkt_eq_a5
