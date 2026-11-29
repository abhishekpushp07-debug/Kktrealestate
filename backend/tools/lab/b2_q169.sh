#!/bin/bash
# B2 Q-169: a throwaway ≥1 M-row lab copy (real rows multiplied, new ids, never touching preview audit data),
# index build time at preview size and at full size, and p95 of first page / filtered page / record search (+archive).
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O; DST=kkt_b2_lab; PORT=8079
python tools/lab/b2_q169.py build $DST > $O/q169_build.log 2>&1 || { cat $O/q169_build.log; exit 1; }
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/b2_$PORT.log 2>&1 &)
for i in $(seq 1 200); do grep -q "background tasks complete" /tmp/b2_$PORT.log && break; sleep 3; done
python tools/lab/b2_q169.py time $DST http://127.0.0.1:$PORT > $O/q169_time.log 2>&1; echo "exit $?" >> $O/q169_time.log
pkill -f "port $PORT"; sleep 2; mongosh --quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null; echo dropped >> $O/q169_time.log
