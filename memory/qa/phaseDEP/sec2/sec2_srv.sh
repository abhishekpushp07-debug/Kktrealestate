#!/bin/bash
# SEC2 lab: sec2_srv.sh copy | srv [TREE] | down     (one fresh preview copy; nothing written to the preview)
#   copy: a private single-node REPLICA SET mongod (27144) so the lab can watch a change stream: every write a probe
#         causes is seen (inserts, updates, deletes, any collection) — the write meter
#   srv:  a backend on the copy (port 8094), fake storage only (routed: the fake Supabase signs uploads)
P=27144; D=/var/lib/kkt_lab/sec2_mongo; DB=kkt_sec2_lab; PORT=8094; mkdir -p /var/lib/kkt_lab
URL="mongodb://127.0.0.1:$P/?replicaSet=rs2"
cd /app/backend && set -a && . /app/backend/.env && set +a
if [ "$1" = down ]; then pkill -f "port $PORT"; fuser -k 8197/tcp 8198/tcp >/dev/null 2>&1; mongosh --port $P --quiet --eval "db.adminCommand({shutdown:1})" >/dev/null 2>&1; sleep 2; rm -rf $D /var/lib/kkt_lab/sec2_fs*; echo down; exit 0; fi
if [ "$1" = copy ]; then
  pkill -f "port $PORT"; mongosh --port $P --quiet --eval "db.adminCommand({shutdown:1})" >/dev/null 2>&1; sleep 2; rm -rf $D; mkdir -p $D
  prlimit --nofile=1048576:1048576 mongod --replSet rs2 --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $D/mongod.log >/dev/null
  mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs2",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' >/dev/null
  for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
  set -o pipefail
  mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet --numParallelCollections=1 | mongorestore --uri="$URL" --archive --quiet --drop --nsFrom="$DB_NAME.*" --nsTo="$DB.*" || { echo "COPY FAILED"; exit 1; }
  echo copied; exit 0
fi
TREE=${2:-/root/sec2wt}
export KKT_FAKE_SUPABASE_PORT=8198 KKT_FAKE_SUPABASE_DIR=/var/lib/kkt_lab/sec2_fsupa KKT_FAKE_STORAGE_PORT=8197 KKT_FAKE_STORAGE_DIR=/var/lib/kkt_lab/sec2_fsto
cd $TREE/backend
FS=$(/root/.venv/bin/python -c "from tools import fake_storage as f; print(f.ensure())")
FSU=$(/root/.venv/bin/python -c "from tools import fake_supabase as f; print(f.ensure())")
pkill -f "port $PORT" ; sleep 1
env SUPABASE_URL= SUPABASE_SERVICE_ROLE_KEY= KKT_SUPABASE_URL=$FSU KKT_SUPABASE_KEY=fake-service-role-key ERP_PUBLIC_URL=http://localhost:$PORT KKT_STORAGE_URL=$FS KKT_STORAGE_GUARD=1 \
  MONGO_URL="$URL" DB_NAME=$DB KKT_PREVIEW_DB=$DB KKT_SRC_DB=$DB KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
  BACKUP_ENABLED=0 MONGO_MAX_POOL=20 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local \
  nohup ${PY:-/root/.venv/bin/python} -m uvicorn server:app --host 127.0.0.1 --port $PORT > /var/lib/kkt_lab/sec2_srv.log 2>&1 &
for i in $(seq 200); do curl -s -m 5 localhost:$PORT/api/health | grep -q '"done":true' && break; sleep 3; done
echo "up $PORT $(curl -s localhost:$PORT/api/health | grep -o '"build":"[^"]*"')"
