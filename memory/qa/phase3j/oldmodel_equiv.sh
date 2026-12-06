#!/usr/bin/env bash
# 3J REQ-419: old-model figures unchanged — pre-3J code (ff743c2, 3IR final) vs 3J tree, each on its own restore of the
# preserved old-model kkt_volume. Log: memory/qa/phase3j/oldmodel_equiv.log
set -u
cd /app/backend
LOG=/app/memory/qa/phase3j/oldmodel_equiv.log
ARC=/app/backups_oldmodel/${1:-kkt_volume}-oldmodel.archive.gz
SRC=${1:-kkt_volume}
URL=$(grep ^MONGO_URL .env | cut -d= -f2- | tr -d '"')
: > $LOG
rm -rf /tmp/eqold && git -C /app worktree add -q -f /tmp/eqold ff743c2 && cp .env /tmp/eqold/backend/.env
cp tools/equiv_3j_oldmodel.py /tmp/eqold/backend/tools/
for side in a b; do
  mongorestore --uri "$URL" --archive="$ARC" --gzip --drop --quiet --nsFrom="$SRC.*" --nsTo="kkt_eqold_$side.*" >> $LOG 2>&1
done
(cd /tmp/eqold/backend && LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local python tools/equiv_3j_oldmodel.py dump kkt_eqold_a /tmp/eqold_a.json >> $LOG 2>&1)
(LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local python tools/equiv_3j_oldmodel.py dump kkt_eqold_b /tmp/eqold_b.json >> $LOG 2>&1)
python tools/equiv_3j_oldmodel.py diff /tmp/eqold_a.json /tmp/eqold_b.json >> $LOG 2>&1
echo "DIFF EXIT $?" >> $LOG
git -C /app worktree remove --force /tmp/eqold
mongosh --quiet "$URL" --eval 'db.getSiblingDB("kkt_eqold_a").dropDatabase(); db.getSiblingDB("kkt_eqold_b").dropDatabase()' >> $LOG 2>&1
echo DONE >> $LOG
