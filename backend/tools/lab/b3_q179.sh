#!/bin/bash
# B3 Q-179 on a copy (release-2 archive or a preview dump): access + stored users/roles before boot (phase-b2-r1 code),
# after this build boots (HEAD code and phase-b2-r1 code on the same data). Usage: b3_q179.sh OUT_DIR r2|preview
cd /app/backend; set -a && . ./.env && set +a
O=$1; MODE=$2; mkdir -p $O; DST=kkt_b3_q179_$MODE; PORT=8077; WT=/tmp/wt_b2r1
[ -d $WT ] || git -C /app worktree add -f $WT phase-b2-r1 > /dev/null 2>&1
cp .env $WT/backend/.env
if [ "$MODE" = r2 ]; then
  mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop
else
  mongodump --uri "$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --quiet --nsFrom="$DB_NAME.*" --nsTo="$DST.*" --drop
fi
(cd $WT/backend && python /app/backend/tools/lab/b3_q179.py --db $DST --out $O/${MODE}_before_b2r1.json)
(DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/b3q_$PORT.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/b3q_$PORT.log && break; sleep 2; done
pkill -f "port $PORT"; sleep 2
python tools/lab/b3_q179.py --db $DST --out $O/${MODE}_after_head.json
(cd $WT/backend && python /app/backend/tools/lab/b3_q179.py --db $DST --out $O/${MODE}_after_b2r1.json)
# the same data booted by phase-b2-r1 itself: HEAD's boot must leave users / roles exactly as b2-r1's boot does
D2=${DST}_b2r1
if [ "$MODE" = r2 ]; then
  mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$D2.*" --drop
else
  mongodump --uri "$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri "$MONGO_URL" --archive --quiet --nsFrom="$DB_NAME.*" --nsTo="$D2.*" --drop
fi
(cd $WT/backend && DB_NAME=$D2 SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > /tmp/b3q2_$PORT.log 2>&1 &)
for i in $(seq 1 150); do grep -q "background tasks complete" /tmp/b3q2_$PORT.log && break; sleep 2; done
pkill -f "port $PORT"; sleep 2
(cd $WT/backend && python /app/backend/tools/lab/b3_q179.py --db $D2 --out $O/${MODE}_b2r1_boot.json)
{ echo "## access before boot vs after HEAD boot (users) and HEAD boot vs phase-b2-r1 boot (users, docs, roles)"
  python tools/lab/b3_q179.py --compare $O/${MODE}_before_b2r1.json $O/${MODE}_after_head.json 2>&1 | grep "users:"
  python tools/lab/b3_q179.py --compare $O/${MODE}_b2r1_boot.json $O/${MODE}_after_head.json $O/${MODE}_after_b2r1.json; echo "exit $?"; } > $O/q179_$MODE.log 2>&1
for d in $DST $D2; do mongosh --quiet "$MONGO_URL/$d" --eval 'db.dropDatabase()' > /dev/null; done
