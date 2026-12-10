#!/bin/bash
# S8 truth harness. Each run: fresh copy of the volume DB (from /root/kkt_db_backups/kkt_volume.archive.gz) + a fresh
# backend on it, then a golden dump. Usage:
#   tools/golden.sh record [REV]   golden from git REV (default HEAD) -> /root/kkt_golden/base.json.gz
#   tools/golden.sh compare        working tree vs the golden (0 differences = pass)
#   tools/golden.sh selftest       plants a changed value in the copy; the diff must report it
# Scratch DBs are dropped at the end (the publish copies every database).
LT=${KKT_LAB_TMP:-/root/kkt_lab_tmp}; mkdir -p $LT  # lab scratch (never /tmp: a restart wipes it)
set -u
MODE=$1; REV=${2:-HEAD}
OUT=${GOLDEN_OUT:-/root/kkt_golden}; mkdir -p $OUT  # A1-e: GOLDEN_ARCHIVE / GOLDEN_SRC pick another data copy
cd ${KKT_TREE:-/app}/backend
set -a; . ./.env; set +a
for P in $(pgrep -x mongod); do prlimit --pid $P --nofile=65536:1048576; done  # 1024 fds: extra DBs abort mongod
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
ARCH=${GOLDEN_ARCHIVE:-/root/kkt_db_backups/kkt_volume.archive.gz}
copy() {  # r1: GOLDEN_DB (or a missing archive) copies a lab database instead; never the preview DB
  if [ -n "${GOLDEN_DB:-}" ] || [ ! -f "$ARCH" ]; then S=${GOLDEN_DB:-${GOLDEN_SRC:-kkt_volume}}
    [ "$S" = "$DB_NAME" ] && { echo "REFUSED: $S is the preview DB"; return 1; }
    mongodump --uri "$MONGO_URL" --db=$S --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --drop --quiet --nsFrom="$S.*" --nsTo="$1.*"
  else mongorestore --uri "$MONGO_URL" --gzip --archive=$ARCH --drop --quiet --nsFrom="${GOLDEN_SRC:-kkt_volume}.*" --nsTo="$1.*"; fi; }
serve() {  # dir db port
  (cd $1 && exec env DB_NAME=$2 ERP_PUBLIC_URL=http://localhost KKT_STORAGE_GUARD=1 KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=true \
    /root/.venv/bin/python -m uvicorn server:app --host 127.0.0.1 --port $3 > $LT/golden_$3.log 2>&1 & echo $! > $LT/golden_$3.pid)  # GS: exec, so $! is the server
  for i in $(seq 1 300); do
    curl -s -m 2 localhost:$3/api/health | grep -q '"done":true' && return 0; sleep 1; done
  echo "backend on $3 did not finish start-up"; return 1
}
stop() {  # GS: the server itself is stopped, then the port must be free (max 20 s) or the run fails loudly
  P=$(cat $LT/golden_$1.pid); kill $P 2>/dev/null
  for i in $(seq 1 30); do kill -0 $P 2>/dev/null || break; sleep 1; done; kill -9 $P 2>/dev/null
  for i in $(seq 1 20); do ss -ltn | grep -q ":$1 " || return 0; sleep 1; done
  echo "STOP FAILED: port $1 still in use after 20 s"; return 1
}
cleanup() { pkill -f "uvicorn server:app --host 127.0.0.1 --port 806" 2>/dev/null; sleep 3; /root/.venv/bin/python -c "
from pymongo import MongoClient;import os;c=MongoClient(os.environ['MONGO_URL']);[c.drop_database(n) for n in c.list_database_names() if n.startswith('kkt_golden')]"; }
trap cleanup EXIT
drop() { /root/.venv/bin/python -c "from pymongo import MongoClient;import os;MongoClient(os.environ['MONGO_URL']).drop_database('$1')"; }
dumpat() {  # dir db port out; r1: returns the dump's own status (it used to return drop's, hiding a failed dump)
  copy $2 && serve $1 $2 $3 && /root/.venv/bin/python tools/golden.py dump --base http://127.0.0.1:$3 --db $2 --out $4; local rc=$?
  stop $3 || rc=1; echo "GSCHECK after stop $3: listeners=$(ss -ltn | grep -c ":$3 ") server_alive=$(kill -0 $(cat $LT/golden_$3.pid) 2>/dev/null && echo yes || echo no) $(date -u +%T)"; drop $2; return $rc
}
case $MODE in
  record)
    rm -f $OUT/base.json.gz $OUT/base2.json.gz $OUT/noise.json $OUT/base.rev  # r1: never keep a stale base2 / noise
    if [ "$REV" = HEAD ] && [ -z "$(git status --porcelain -- . ':!tools/golden.*')" ]; then DIR=${KKT_TREE:-/app}/backend
    else rm -rf $LT/goldrev && git -C /app worktree add -q -f $LT/goldrev "$REV" && cp .env $LT/goldrev/backend/.env \
      && cp tools/golden.py tools/_env.py $LT/goldrev/backend/tools/ && DIR=$LT/goldrev/backend; fi
    dumpat $DIR kkt_golden_a 8061 $OUT/base.json.gz || { echo "RECORD FAILED: first dump"; exit 1; }
    # second run of the same code (the same-code control): refreshes base2 and calibrates today's noise
    dumpat $DIR kkt_golden_a 8061 $OUT/base2.json.gz || { echo "RECORD FAILED: second dump (base2)"; exit 1; }
    /root/.venv/bin/python tools/golden.py noise $OUT/base.json.gz $OUT/base2.json.gz $OUT/noise.json || exit 1
    git -C $DIR rev-parse --short HEAD > $OUT/base.rev; echo "recorded $(cat $OUT/base.rev): base + base2 + noise $(date -u +%FT%TZ)"
    [ -d $LT/goldrev ] && git -C /app worktree remove --force $LT/goldrev ;;
  compare)
    dumpat ${KKT_TREE:-/app}/backend kkt_golden_b 8062 $OUT/new.json.gz
    echo "golden from $(cat $OUT/base.rev) vs working tree:"; /root/.venv/bin/python tools/golden.py diff $OUT/base.json.gz $OUT/new.json.gz $OUT/noise.json ;;
  selftest)
    copy kkt_golden_c
    /root/.venv/bin/python - <<'EOF'
import os
from pymongo import MongoClient
d = MongoClient(os.environ["MONGO_URL"])["kkt_golden_c"]
c = d.customers.find_one({}, sort=[("id", 1)])
d.customers.update_one({"_id": c["_id"]}, {"$set": {"full_name": c["full_name"] + " PLANTED"}})
print("planted: customer[0].full_name ->", c["full_name"] + " PLANTED")
EOF
    serve ${KKT_TREE:-/app}/backend kkt_golden_c 8063 && /root/.venv/bin/python tools/golden.py dump --base http://127.0.0.1:8063 --db kkt_golden_c --out $OUT/planted.json.gz
    stop 8063; drop kkt_golden_c
    /root/.venv/bin/python tools/golden.py diff $OUT/base.json.gz $OUT/planted.json.gz $OUT/noise.json > $OUT/selftest.txt
    if grep -q "PLANTED" $OUT/selftest.txt; then echo "SELFTEST PASS: the planted change is reported:"; grep PLANTED $OUT/selftest.txt | head -5
    else echo "SELFTEST FAIL: planted change not reported"; exit 1; fi ;;
esac
