#!/bin/bash
# R12b-K lab library (sourced). Private RS mongod 27141 (0.5 GB cache) on /var/lib/kkt_lab; servers on 8065 with FAKE
# storage + Supabase off; never the preview DB (read once per copy by mongodump).
cd /app/backend && set -a && . /app/backend/.env && set +a
PREVIEW_URL=$MONGO_URL; PREVIEW_DB=$DB_NAME
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python; MP=27141; MD=$KKT_LAB_TMP/r12bk_mongo; M=mongodb://127.0.0.1:$MP; PORT=8065
T22=/root/r12bkwt; T21=$KKT_LAB_TMP/wt_1221; T02=$KKT_LAB_TMP/wt_1202
export KKT_FAKE_SUPABASE_PORT=8196 KKT_FAKE_SUPABASE_DIR=$KKT_LAB_TMP/r12bk_fsupa KKT_FAKE_STORAGE_PORT=8195 KKT_FAKE_STORAGE_DIR=$KKT_LAB_TMP/r12bk_fsto
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $O/steps.txt; }
mup() { mongosh --port $MP --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && return 0
  rm -rf $MD; mkdir -p $MD
  prlimit --nofile=1048576:1048576 mongod --port $MP --dbpath $MD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.5 --replSet rs1 --fork --logpath $MD/mongod.log >/dev/null
  mongosh --port $MP --quiet --eval 'rs.initiate({_id:"rs1",members:[{_id:0,host:"127.0.0.1:'$MP'"}]})' >/dev/null
  for i in $(seq 30); do mongosh --port $MP --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -q true && return 0; sleep 1; done; }
mdown() { pkill -f "port $PORT"; mongosh --port $MP --quiet --eval "db.adminCommand({shutdown:1,force:true})" >/dev/null 2>&1; sleep 2; rm -rf $MD; }
snap() { set -o pipefail; mongodump --uri="$PREVIEW_URL" --db=$PREVIEW_DB --archive=$1 --quiet --numParallelCollections=1; }  # read the preview once
rest() { mongorestore --uri=$M --archive=$1 --quiet --drop --nsFrom="$PREVIEW_DB.*" --nsTo="$2.*"; }
drop() { mongosh --port $MP --quiet --eval "db.getSiblingDB('$1').dropDatabase()" >/dev/null; }
srv() {  # srv TREE DB LOG [ENV=...]: a backend on the copy; waits until startup done (≤ 15 min)
  pkill -f "port $PORT"; sleep 1
  FS=$(cd $T22/backend && $PY -c "from tools import fake_storage as f; print(f.ensure())")
  (cd $1/backend && env SUPABASE_URL= SUPABASE_SERVICE_ROLE_KEY= KKT_SUPABASE_URL= KKT_SUPABASE_KEY= ERP_PUBLIC_URL= KKT_STORAGE_URL=$FS KKT_STORAGE_GUARD=1 \
    MONGO_URL=$M DB_NAME=$2 KKT_PREVIEW_DB=$2 KKT_SRC_DB=$2 KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=${ASOF:-false} DEMO_AUTO_REFRESH=false \
    BACKUP_ENABLED=0 MONGO_MAX_POOL=20 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local ${@:4} \
    nohup $PY -m uvicorn server:app --host 127.0.0.1 --port $PORT > $3 2>&1 &)
  for i in $(seq 300); do curl -s -m 5 localhost:$PORT/api/health | grep -q '"done":true' && return 0; sleep 3; done; return 1; }
stop() { pkill -f "port $PORT"; for i in $(seq 20); do pgrep -f "port $PORT" >/dev/null || return 0; sleep 1; done; pkill -9 -f "port $PORT"; }
migs() { mongosh --port $MP --quiet $1 --eval 'JSON.stringify(db.migrations.find({},{_id:0,step:1,version:1,took_s:1}).sort({step:1}).toArray())'; }
facts() {  # facts NAME DB LOG: health, watermarks, startup lines, error lines
  curl -s localhost:$PORT/api/health > $O/$1_health.json; migs $2 > $O/$1_migs.json
  grep -E '^\[startup\]|^\[trf1r\]|^\[cnt1\]|^\[phase7\]' $3 | cut -c1-400 > $O/$1_steps.log
  echo "$1 $(python3 -c "import json;d=json.load(open('$O/$1_health.json'));print(d.get('version'),d.get('build'),d.get('status'),d.get('startup',{}).get('phase'),d.get('transaction_mode'))" 2>&1 | tail -1) ran=$(grep -c ' ok in ' $O/$1_steps.log) tracebacks=$(grep -c Traceback $3) errors=$(grep -cE ' ERROR |\] failed' $3)" >> $O/facts.txt; }
