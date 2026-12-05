#!/usr/bin/env bash
# 3J deploy check: start-up on a copy that still has old-model bookings (like production) — twice — and prove the
# start-up migrations are idempotent: money fingerprint unchanged, indexes created, migrations recorded once.
set -u
cd /app/backend
O=/app/memory/qa/phase3j; LOG=$O/deploycheck.log; : > $LOG
URL=$(grep ^MONGO_URL .env | cut -d= -f2- | tr -d '"')
ARC=/app/backups_oldmodel/kkt_volume-oldmodel.archive.gz
DB=kkt_deploycheck
export DB
mongorestore --uri "$URL" --archive="$ARC" --gzip --drop --quiet --nsFrom="kkt_volume.*" --nsTo="$DB.*" >> $LOG 2>&1
fp() {
  DB=$DB python3 - <<'PY'
import hashlib, json, os
from pymongo import MongoClient
from dotenv import dotenv_values
d = MongoClient(dotenv_values("/app/backend/.env")["MONGO_URL"])[os.environ["DB"]]
b = list(d.bookings.find({}, {"_id": 0, "id": 1, "agreement_value_paise": 1, "pricing.model": 1, "cash_agreed_paise": 1,
    "account_agreed_paise": 1, "summary": 1, "other_charges": 1}).sort("id", 1))
pay = list(d.payments.find({}, {"_id": 0, "id": 1, "amount_paise": 1, "allocations": 1, "status": 1}).sort("id", 1))
ix = sum(len(d[c].index_information()) for c in d.list_collection_names())
print(json.dumps({"bookings": len(b), "old_model": sum(1 for x in b if (x.get("pricing") or {}).get("model") != "3j-v2"),
    "money_md5": hashlib.md5(json.dumps([b, pay], sort_keys=True, default=str).encode()).hexdigest(),
    "payments": len(pay), "ledger_rows": d.ledger_entries.count_documents({}), "indexes": ix,
    "migrations": d.migrations.count_documents({})}))
PY
}
echo "restored: $(fp)" >> $LOG
for run in 1 2 3; do
  if [ $run = 3 ]; then  # fresh-install proof: every secondary index dropped → start-up must create them again
    DB=$DB python3 -c "
import os
from pymongo import MongoClient
from dotenv import dotenv_values
d = MongoClient(dotenv_values('/app/backend/.env')['MONGO_URL'])[os.environ['DB']]
[d[c].drop_indexes() for c in d.list_collection_names()]
d.startup_lock.drop() if 'startup_lock' in d.list_collection_names() else None"
    echo "indexes dropped: $(fp)" >> $LOG
  fi
  DB_NAME=$DB DEMO_AUTO_REFRESH=false BACKUP_ENABLED=0 timeout 300 python -m uvicorn server:app --host 127.0.0.1 --port 8051 --workers 1 > $O/deploycheck_boot$run.log 2>&1 &
  PID=$!
  ok=0; for i in $(seq 1 120); do curl -sf http://127.0.0.1:8051/api/health > $O/deploycheck_health$run.json 2>/dev/null && { ok=1; break; }; sleep 1; done
  for i in $(seq 1 240); do curl -s http://127.0.0.1:8051/api/health | grep -q '"done":true' && break; sleep 1; done  # start-up finished
  curl -s http://127.0.0.1:8051/api/health > $O/deploycheck_health$run.json
  echo "boot $run health_ok=$ok after ${i}s: $(head -c 300 $O/deploycheck_health$run.json)" >> $LOG
  kill $PID; wait $PID 2>/dev/null
  echo "after boot $run: $(fp)" >> $LOG
  grep -ciE "Traceback|ERROR" $O/deploycheck_boot$run.log | sed "s/^/boot $run error lines: /" >> $LOG
done
mongosh --quiet "$URL" --eval 'db.getSiblingDB("'$DB'").dropDatabase()' > /dev/null
echo DONE >> $LOG
