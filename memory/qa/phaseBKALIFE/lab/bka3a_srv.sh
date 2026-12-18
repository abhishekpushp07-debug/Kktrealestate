#!/bin/bash
# BKA3a lab: [RS=1] bka3a_srv.sh copy | srv MODE PORT [TREE] | down   (RS=1: the copy is a one-node replica set)
#   copy: private mongod 27141 with a fresh copy of the preview DB (read once) as kkt_bka3a_lab
#   srv:  a backend on the copy with FAKE storage only (never the real Supabase / Emergent storage):
#         MODE routed → the fake Supabase is routed (signed / TUS path); MODE server → Supabase off (server path)
P=27141; D=/var/lib/kkt_lab/bka3a_mongo; DB=kkt_bka3a_lab; mkdir -p /var/lib/kkt_lab
cd /app/backend && set -a && . /app/backend/.env && set +a
if [ "$1" = down ]; then pkill -f "port 8092"; fuser -k 8195/tcp 8196/tcp >/dev/null 2>&1; mongosh --port $P --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; sleep 2; rm -rf $D /var/lib/kkt_lab/bka3a_fs*; echo down; exit 0; fi
if [ "$1" = copy ]; then
  mongosh --port $P --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; sleep 2; rm -rf $D; mkdir -p $D
  prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --fork --logpath $D/mongod.log ${RS:+--replSet rs1} >/dev/null
  if [ -n "$RS" ]; then  # LED1: RS=1 → a one-node replica set (transactions), direct connections unchanged
    mongosh --port $P --quiet --eval 'rs.initiate({_id:"rs1",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' >/dev/null
    for i in $(seq 1 30); do mongosh --port $P --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && break; sleep 1; done
  fi
  set -o pipefail  # 12.1.2: a dump that dies (mongodump's parallel panic) must fail the copy, not leave half a copy
  mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet --numParallelCollections=1 | mongorestore --uri=mongodb://127.0.0.1:$P --archive --quiet --drop --nsFrom="$DB_NAME.*" --nsTo="$DB.*" || { echo "COPY FAILED"; exit 1; }
  echo copied; exit 0
fi
TREE=${4:-/root/bka3cwt}; PORT=$3
export KKT_FAKE_SUPABASE_PORT=8196 KKT_FAKE_SUPABASE_DIR=/var/lib/kkt_lab/bka3a_fsupa KKT_FAKE_STORAGE_PORT=8195 KKT_FAKE_STORAGE_DIR=/var/lib/kkt_lab/bka3a_fsto
cd $TREE/backend
FS=$(/root/.venv/bin/python -c "from tools import fake_storage as f; print(f.ensure())")
FSU=$(/root/.venv/bin/python -c "from tools import fake_supabase as f; print(f.ensure())")
if [ "$2" = routed ]; then SU=$FSU; SK=fake-service-role-key; PUB=http://localhost:$PORT; else SU=; SK=; PUB=; fi
pkill -f "port $PORT" ; sleep 1
env SUPABASE_URL= SUPABASE_SERVICE_ROLE_KEY= KKT_SUPABASE_URL=$SU KKT_SUPABASE_KEY=$SK ERP_PUBLIC_URL=$PUB KKT_STORAGE_URL=$FS KKT_STORAGE_GUARD=1 \
  MONGO_URL=mongodb://127.0.0.1:$P DB_NAME=$DB KKT_PREVIEW_DB=$DB KKT_SRC_DB=$DB KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
  BACKUP_ENABLED=0 MONGO_MAX_POOL=20 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local \
  nohup /root/.venv/bin/uvicorn server:app --host 127.0.0.1 --port $PORT > /var/lib/kkt_lab/bka3a_srv_$PORT.log 2>&1 &
for i in $(seq 200); do curl -s -m 5 localhost:$PORT/api/health | grep -q '"done":true' && break; sleep 3; done
echo "up $PORT $2 $(curl -s localhost:$PORT/api/health | grep -o '"build":"[^"]*"')"
