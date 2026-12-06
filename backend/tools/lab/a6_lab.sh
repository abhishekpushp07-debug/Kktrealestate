#!/bin/bash
# A6 lab: Q-160 tie-out on preview + volume copies; Q-161 timing.
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
run() {  # $1 db  $2 port  $3 tag
  (DB_NAME=$1 SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $2 > /tmp/a5_$2.log 2>&1 &)
  for i in $(seq 1 90); do curl -s -o /dev/null http://127.0.0.1:$2/api/health && break; sleep 2; done
  python tools/lab/a6_tieout.py http://127.0.0.1:$2 > $O/q160_$3.log 2>&1; echo "EXIT $?" >> $O/q160_$3.log
}
stop() { pkill -f "uvicorn server:app --host 127.0.0.1 --port $1"; sleep 2; mongosh -quiet "$MONGO_URL/$2" --eval 'db.dropDatabase()' > /dev/null 2>&1; }
mongodump --uri "$MONGO_URL" --db $DB_NAME --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --drop --quiet --nsFrom="$DB_NAME.*" --nsTo="kkt_eq_a6p.*"
run kkt_eq_a6p 8073 preview; stop 8073 kkt_eq_a6p
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="kkt_eq_a6.*" --drop
run kkt_eq_a6 8074 volume; sleep 65
DB_NAME=kkt_eq_a6 CODES=SAL-1,SAL-2,SAL-3,SAL-4,SAL-5 SECTION=sal python tools/lab/a4_timing.py http://127.0.0.1:8074 > $O/q161_timing.log 2>&1; echo "EXIT $?" >> $O/q161_timing.log
stop 8074 kkt_eq_a6
