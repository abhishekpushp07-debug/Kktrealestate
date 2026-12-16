#!/bin/bash
# A2 Q-140 Financials golden. Both runs serve one frozen copy of the preview DB, so only code can differ.
#   tools/fin_golden.sh snapshot          freeze preview data -> /root/kkt_golden/fin_src.archive.gz (once per phase)
#   tools/fin_golden.sh record REV        FIN golden of git REV -> fin_base.json.gz (+ a second run for noise)
#   tools/fin_golden.sh compare           working tree vs fin_base (0 differences = pass)
LT=${KKT_LAB_TMP:-/root/kkt_lab_tmp}; mkdir -p $LT  # lab scratch (never /tmp: a restart wipes it)
set -u
MODE=$1; REV=${2:-HEAD}
OUT=/root/kkt_golden; mkdir -p $OUT
cd ${KKT_TREE:-/app}/backend; set -a; . ./.env; set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
ARCH=$OUT/fin_src.archive.gz
copy() { mongorestore --uri "$MONGO_URL" --gzip --archive=$ARCH --drop --quiet --nsFrom="$DB_NAME.*" --nsTo="$1.*"; }
serve() {
  (cd $1 && DB_NAME=$2 ERP_PUBLIC_URL=http://localhost KKT_STORAGE_GUARD=1 KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=true \
    /root/.venv/bin/python -m uvicorn server:app --host 127.0.0.1 --port $3 > $LT/fingold_$3.log 2>&1 & echo $! > $LT/fingold_$3.pid)
  for i in $(seq 1 300); do curl -s -m 2 localhost:$3/api/health | grep -q '"done":true' && return 0; sleep 1; done
  echo "backend on $3 did not start"; return 1
}
stop() { P=$(cat $LT/fingold_$1.pid); kill $P 2>/dev/null; pkill -f "port $1" 2>/dev/null; for i in $(seq 1 30); do kill -0 $P 2>/dev/null || return 0; sleep 1; done; kill -9 $P; }
drop() { /root/.venv/bin/python -c "from pymongo import MongoClient;import os;MongoClient(os.environ['MONGO_URL']).drop_database('$1')"; }
dumpat() { copy $2 && serve $1 $2 $3 && /root/.venv/bin/python tools/fin_golden.py --base http://127.0.0.1:$3 --db $2 --out $4; local rc=$?
  stop $3; drop $2; return $rc; }  # r1: the dump's own status
case $MODE in
  snapshot) mongodump --uri "$MONGO_URL" --db "$DB_NAME" --gzip --archive=$ARCH --quiet && ls -la $ARCH ;;
  record)  # r1: REV HEAD = KKT_TREE as it is (clean), no extra checkout (disk)
    rm -f $OUT/fin_base.json.gz $OUT/fin_base2.json.gz $OUT/fin_noise.json
    if [ "$REV" = HEAD ] && [ -z "$(git status --porcelain -- . ':!tools/fin_golden.*' ':!tools/golden.*')" ]; then DIR=$PWD
    else rm -rf $LT/finrev && git -C /app worktree add -q -f $LT/finrev "$REV" && cp .env $LT/finrev/backend/.env \
      && cp tools/fin_golden.py tools/golden.py tools/_env.py $LT/finrev/backend/tools/ && DIR=$LT/finrev/backend; fi
    dumpat $DIR kkt_fingold_a 8065 $OUT/fin_base.json.gz || { echo "RECORD FAILED: first dump"; exit 1; }
    dumpat $DIR kkt_fingold_a 8065 $OUT/fin_base2.json.gz || { echo "RECORD FAILED: second dump"; exit 1; }
    /root/.venv/bin/python tools/golden.py noise $(/root/.venv/bin/python -c "import sys;sys.path.insert(0,'tools');import fin_golden as f;print(f.wrapped('$OUT/fin_base.json.gz'), f.wrapped('$OUT/fin_base2.json.gz'))") $OUT/fin_noise.json
    git -C $DIR rev-parse --short HEAD > $OUT/fin_base.rev
    [ -d $LT/finrev ] && git -C /app worktree remove --force $LT/finrev ;;
  compare)
    dumpat ${KKT_TREE:-/app}/backend kkt_fingold_b 8066 $OUT/fin_new.json.gz
    echo "FIN golden from $(cat $OUT/fin_base.rev) vs working tree:"
    /root/.venv/bin/python tools/fin_golden.py --diff $OUT/fin_base.json.gz $OUT/fin_new.json.gz --noise $OUT/fin_noise.json ;;
  diffonly) /root/.venv/bin/python tools/fin_golden.py --diff $OUT/fin_base.json.gz $OUT/fin_new.json.gz --noise $OUT/fin_noise.json ;;
esac
