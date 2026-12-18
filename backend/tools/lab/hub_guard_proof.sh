#!/bin/bash
# Proof the hub guard trips: volume copy, current code vs the reverted pure-ASGI middleware (worktree), pinned as-of.
# Usage: hub_guard_proof.sh [asgi|current ...]   GOLDEN_FIRST=1 runs the golden dump first (same request history as S8).
cd /app/backend; set -a; . ./.env; set +a
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
rm -rf /tmp/wt_asgi && git -C /app worktree add -q -f /tmp/wt_asgi HEAD && cp .env /tmp/wt_asgi/backend/.env
cp /tmp/infra.py /tmp/wt_asgi/backend/infra.py; cp /tmp/loadshed.py /tmp/wt_asgi/backend/services/loadshed.py
cp /tmp/server.py /tmp/wt_asgi/backend/server.py; cp tools/hub_tieout.py /tmp/wt_asgi/backend/tools/
PORT=8071
for name in ${@:-asgi current}; do
  [ $name = asgi ] && DIR=/tmp/wt_asgi/backend || DIR=/app/backend
  PORT=$((PORT + 1))
  mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --drop --quiet \
    --nsFrom='kkt_volume.*' --nsTo='kkt_hubproof.*'
  (cd $DIR && DB_NAME=kkt_hubproof ERP_PUBLIC_URL=http://localhost KKT_STORAGE_GUARD=1 KKT_JOB_SETTLE_S=86400 \
    SEEDER_AS_OF_ENABLED=true /root/.venv/bin/python -m uvicorn server:app --host 127.0.0.1 --port $PORT \
    > /tmp/hubproof_$name.log 2>&1 & echo $! > /tmp/hubproof.pid)
  for i in $(seq 1 300); do curl -s -m 2 localhost:$PORT/api/health | grep -q '"done":true' && break; sleep 1; done
  echo "== $name pid $(cat /tmp/hubproof.pid) port $PORT dir $DIR"
  [ -n "$GOLDEN_FIRST" ] && /root/.venv/bin/python tools/golden.py dump --base http://127.0.0.1:$PORT --db kkt_hubproof \
    --out /tmp/hubproof_$name.json.gz > /tmp/hubproof_dump_$name.log 2>&1
  /root/.venv/bin/python tools/hub_tieout.py http://127.0.0.1:$PORT 2026-11-20
  P=$(cat /tmp/hubproof.pid); kill $P; for i in $(seq 1 30); do kill -0 $P 2>/dev/null || break; sleep 1; done
  /root/.venv/bin/python -c "from pymongo import MongoClient;import os;MongoClient(os.environ['MONGO_URL']).drop_database('kkt_hubproof')"
done
git -C /app worktree remove --force /tmp/wt_asgi
echo PROOF DONE
