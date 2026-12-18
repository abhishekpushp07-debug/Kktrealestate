#!/bin/bash
# 3S item 6: the four stand-alone QA tools on the v2 price card, against a scratch copy + fake storage (never preview / real storage).
cd /app/backend
set -a && . ./.env && set +a
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=${LOGIN_RATE_LIMIT_BYPASS_TOKEN:-kkt-test-bypass-local}
O=/app/memory/qa/phase3s/tools; mkdir -p $O
S=kkt_3s_tools; P=8061
echo "start $(date -u +%T)" > $O/tools.log
mongosh --quiet --eval "db.getSiblingDB('$S').dropDatabase()" >/dev/null
mongodump --uri="$MONGO_URL" --db=test_database --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --nsFrom="test_database.*" --nsTo="$S.*" --quiet
export KKT_STORAGE_URL=$(python -c "from tools import fake_storage; print(fake_storage.ensure())") KKT_STORAGE_GUARD=1
DB_NAME=$S KKT_ROLE=test BACKUP_ENABLED=0 DEMO_AUTO_REFRESH=false ACCESS_TOKEN_MINUTES=120 KKT_SELF_BASE=http://127.0.0.1:$P \
  python -m uvicorn server:app --host 127.0.0.1 --port $P --log-level warning > $O/backend.log 2>&1 &
BP=$!
for i in $(seq 1 60); do curl -sf -o /dev/null http://127.0.0.1:$P/api/health && break; sleep 1; done
STORY_BASE=http://127.0.0.1:$P DB_NAME=$S timeout 900 python -m tools.story_s3 > $O/story_s3.log 2>&1; echo "story_s3 exit $?" >> $O/tools.log
mongosh --quiet --eval "db.getSiblingDB('$S').waivers.updateMany({reason:/^Demo:/},[{\$set:{reason:{\$concat:['old-',\$reason]}}}])" > /dev/null  # scratch only: make demo_3e book fresh on v2
STORY_BASE_URL=http://127.0.0.1:$P DB_NAME=$S timeout 600 python -m tools.demo_3e > $O/demo_3e.log 2>&1; echo "demo_3e exit $?" >> $O/tools.log
LT_BASE_URL=http://127.0.0.1:$P LT_EMAIL=admin@kkt.in LT_PASSWORD=$DEMO_PASSWORD LOGIN_RATE_LIMIT_BYPASS_TOKEN=$LOGIN_RATE_LIMIT_BYPASS_TOKEN \
  timeout 900 python tools/loadtest_journeys.py --stages 10,30 --stage-min 1 > $O/loadtest.log 2>&1; echo "loadtest_journeys exit $?" >> $O/tools.log
kill $BP; sleep 2
for w in setup races teardown; do
  timeout 1800 python -m tools.db_audit_drills $w --label 3s --reps 3 >> $O/db_audit_drills.log 2>&1; echo "db_audit_drills $w exit $?" >> $O/tools.log
done
echo "real storage writes in $S: $(mongosh --quiet --eval "db.getSiblingDB('$S').storage_ledger.countDocuments({real:true})")" >> $O/tools.log
echo "end $(date -u +%T)" >> $O/tools.log
