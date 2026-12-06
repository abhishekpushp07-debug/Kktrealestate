#!/bin/bash
# S9 lab: build the generated "load company" once (real API → every business rule holds) and archive it outside /app.
# Never touches test_database; the scratch DB is dropped at the end.
set -u
cd /app/backend
set -a; . ./.env; set +a
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done  # 1024 fds: extra DBs abort mongod
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
DB=kkt_lab_gen; PORT=8091; ARCH=/root/kkt_db_backups/kkt_lab_gen.archive.gz
python -c "from pymongo import MongoClient;import os;MongoClient(os.environ['MONGO_URL']).drop_database('$DB')"
DB_NAME=$DB ERP_PUBLIC_URL=http://localhost KKT_STORAGE_GUARD=1 KKT_JOB_SETTLE_S=86400 \
  nohup python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/lab_gen_backend.log 2>&1 &
PID=$!
for i in $(seq 1 300); do curl -s -m 2 localhost:$PORT/api/health | grep -q '"done":true' && break; sleep 1; done
time python tools/volume_seed.py --base http://127.0.0.1:$PORT --db $DB --projects 3 --towers 12 --floors 25 \
  --customers 1000 --bookings 900 --payments 30000 --leads 500
kill $PID; sleep 5; pkill -f "port $PORT" ; sleep 2
mongodump --uri "$MONGO_URL" --db $DB --gzip --archive=$ARCH --quiet && echo "archived $(du -h $ARCH | cut -f1) -> $ARCH"
python - <<EOF
import os
from pymongo import MongoClient
d = MongoClient(os.environ["MONGO_URL"])["$DB"]
print({c: d[c].count_documents({}) for c in ("projects", "blocks", "flats", "customers", "bookings", "payments", "leads")})
MongoClient(os.environ["MONGO_URL"]).drop_database("$DB")
EOF
echo GEN DONE
