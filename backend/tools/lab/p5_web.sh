#!/bin/bash
# GT1 (release gate row 7, website part): the P5 leak labs A4 / A5 / A6 on one scratch copy, with the server URL and
# DEMO_PASSWORD passed by the gate itself (R10 and R11 needed a side script: A5/A6 read the URL from argv[1]).
# usage: p5_web.sh TREE OUT_DIR [SRC_DB=kkt_oa2_src] [PORT=8054] [MONGO_PORT=27125]
#   → OUT_DIR/p5_web_{a4,a5,a6}.log and one line "p5_web a4: … a5: … a6: …" on stdout; exit 0 only if all three exit 0.
set -u
T=$1; O=$2; SRC=${3:-kkt_oa2_src}; PORT=${4:-8054}; P=${5:-27125}
D=kkt_p5web_lab; LD=/var/lib/kkt_lab/p5web_mongo_$P; LURL=mongodb://127.0.0.1:$P
cd "$T/backend" && set -a && . /app/backend/.env && set +a
PREVIEW_URL=$MONGO_URL
[ "$SRC" = "$DB_NAME" ] && { echo "refused: the source must be a lab copy, not the app's own DB"; exit 2; }
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
down() { pkill -f "port $PORT"; mongosh --port $P --quiet --eval "db.adminCommand({shutdown:1})" > /dev/null 2>&1; sleep 2; rm -rf $LD; }
down; mkdir -p $LD $O
prlimit --nofile=1048576:1048576 mongod --port $P --dbpath $LD --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $LD/mongod.log > /dev/null
mongodump --uri="$PREVIEW_URL" --db=$SRC --archive --quiet | mongorestore --uri="$LURL" --archive --quiet --drop --nsFrom="$SRC.*" --nsTo="$D.*"
KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false bash tools/lab/oa2_srv.sh "$T" $D $PORT $LURL > /dev/null
export DEMO_PASSWORD=$(/root/.venv/bin/python -c "import sys; sys.path.insert(0, 'tools'); from _env import DEMO_PASSWORD; print(DEMO_PASSWORD)")
rc=0
MONGO_URL=$LURL DB_NAME=$D timeout 900 /root/.venv/bin/python tools/lab/a4_leak.py > $O/p5_web_a4.log 2>&1; e=$?; echo "EXIT $e" >> $O/p5_web_a4.log; rc=$((rc | e))
for a in a5 a6; do
  MONGO_URL=$LURL DB_NAME=$D timeout 900 /root/.venv/bin/python tools/lab/${a}_leak.py http://127.0.0.1:$PORT > $O/p5_web_$a.log 2>&1
  e=$?; echo "EXIT $e" >> $O/p5_web_$a.log; rc=$((rc | e))
done
down
echo "p5_web $(for a in a4 a5 a6; do echo -n "$a: $(tail -2 $O/p5_web_$a.log | tr '\n' ' ') "; done)"
exit $rc
