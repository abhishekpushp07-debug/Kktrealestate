#!/bin/bash
# R0: pay-then-read drill (500×, two servers) + 20-receipt race across two servers, on a scratch copy + fake storage.
cd /app/backend
set -a && . ./.env && set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
O=/app/memory/qa/phaseR0; S=kkt_r0_drill
echo "start $(date -u +%T)" > $O/drill.log
mongosh --quiet --eval "db.getSiblingDB('$S').dropDatabase()" >/dev/null
mongodump --uri="$MONGO_URL" --db=test_database --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --nsFrom="test_database.*" --nsTo="$S.*" --quiet
export KKT_STORAGE_URL=$(python -c "from tools import fake_storage; print(fake_storage.ensure())") KKT_STORAGE_GUARD=1
for P in 8071 8072; do
  DB_NAME=$S KKT_ROLE=test BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false ACCESS_TOKEN_MINUTES=120 \
    python -m uvicorn server:app --host 127.0.0.1 --port $P --log-level warning > $O/drill_backend_$P.log 2>&1 &
done
for i in $(seq 1 60); do curl -sf -o /dev/null http://127.0.0.1:8071/api/health && curl -sf -o /dev/null http://127.0.0.1:8072/api/health && break; sleep 1; done
timeout 1500 python tools/pay_read_drill.py http://127.0.0.1:8071 http://127.0.0.1:8072 500 $O/pay_read_drill.json >> $O/drill.log 2>&1
echo "drill exit $?" >> $O/drill.log
timeout 300 python tools/receipt_race.py http://127.0.0.1:8071 http://127.0.0.1:8072 20 $O/receipt_race.json >> $O/drill.log 2>&1
echo "race exit $?" >> $O/drill.log
pkill -f "port 8071"; pkill -f "port 8072"
echo "end $(date -u +%T)" >> $O/drill.log
