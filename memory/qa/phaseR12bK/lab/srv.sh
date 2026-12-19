#!/bin/bash
# R12b-K: a backend from TREE on the private copy (27141, kkt_bka3a_lab), port 8092, fake storage only (fakes from /app's tools).
TREE=$1; P=27141; DB=kkt_bka3a_lab; PORT=8092
cd /app/backend && set -a && . /app/backend/.env && set +a
export KKT_FAKE_SUPABASE_PORT=8196 KKT_FAKE_SUPABASE_DIR=/var/lib/kkt_lab/bka3a_fsupa KKT_FAKE_STORAGE_PORT=8195 KKT_FAKE_STORAGE_DIR=/var/lib/kkt_lab/bka3a_fsto
FS=$(/root/.venv/bin/python -c "from tools import fake_storage as f; print(f.ensure())")
pkill -f "port $PORT"; sleep 1; cd $TREE/backend
env SUPABASE_URL= SUPABASE_SERVICE_ROLE_KEY= KKT_SUPABASE_URL= KKT_SUPABASE_KEY= ERP_PUBLIC_URL= KKT_STORAGE_URL=$FS KKT_STORAGE_GUARD=1 \
  MONGO_URL=mongodb://127.0.0.1:$P DB_NAME=$DB KKT_PREVIEW_DB=$DB KKT_SRC_DB=$DB KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
  BACKUP_ENABLED=0 MONGO_MAX_POOL=20 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local \
  nohup /root/.venv/bin/uvicorn server:app --host 127.0.0.1 --port $PORT > /var/lib/kkt_lab/bka3a_srv_$PORT.log 2>&1 &
for i in $(seq 300); do curl -s -m 5 localhost:$PORT/api/health | grep -q '"done":true' && break; sleep 2; done
echo "up $PORT $(curl -s localhost:$PORT/api/health | grep -o '"version":"[^"]*"')"
