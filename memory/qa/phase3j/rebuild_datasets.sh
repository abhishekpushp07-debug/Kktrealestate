#!/usr/bin/env bash
# 3J-D REQ-417: rebuild kkt_volume and kkt_medium on the v2 price model (one heavy job at a time; state + log on /app).
set -uo pipefail
cd /app/backend
OUT=/app/memory/qa/phase3j
LOG=$OUT/rebuild.log
STATE=$OUT/rebuild.state
KEEP=/app/backups_oldmodel
URL=$(grep '^MONGO_URL=' .env | cut -d= -f2- | tr -d '"')
step() { echo "$1" > "$STATE"; echo "=== $(date -u +%FT%TZ) $1" >> "$LOG"; }
mkdir -p "$KEEP"
export LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local  # scratch backends only (the seeders send this header)

step "1 preserve old-model copies"
for d in kkt_volume kkt_medium; do
  [ -s "$KEEP/$d-oldmodel.archive.gz" ] || mongodump --uri="$URL" --db="$d" --archive="$KEEP/$d-oldmodel.archive.gz" --gzip --quiet >> "$LOG" 2>&1
done
ls -la "$KEEP" >> "$LOG"; df -h /app | tail -1 >> "$LOG"

step "2 kkt_volume start fresh (bookings and dependents only)"
DB_NAME=kkt_volume python - >> "$LOG" 2>&1 <<'EOF'
import asyncio, os
from dotenv import load_dotenv
load_dotenv(".env")
from motor.motor_asyncio import AsyncIOMotorClient
from services import start_fresh as SF
dbx = AsyncIOMotorClient(os.environ["MONGO_URL"])["kkt_volume"]
print("removed", asyncio.run(SF.purge(dbx)))
EOF

step "3 kkt_volume seed on v2 (private backend :8002)"
DB_NAME=kkt_volume nohup python -m uvicorn server:app --port 8002 --log-level warning >> $OUT/rebuild_8002.log 2>&1 &
PID=$!
for i in $(seq 1 90); do curl -sf localhost:8002/api/health >/dev/null && break; sleep 1; done
DB_NAME=kkt_volume python tools/volume_seed.py --base http://127.0.0.1:8002 --db kkt_volume >> "$LOG" 2>&1
echo "volume seed rc $?" >> "$LOG"
kill $PID; sleep 2

step "4 kkt_medium = copy of the v2 demo story + top-up"
python tools/medium_profile.py >> "$LOG" 2>&1
echo "medium rc $?" >> "$LOG"

step "5 counts"
for d in kkt_volume kkt_medium; do
  mongosh --quiet "$URL/$d" --eval 'print(db.getName(), "bookings", db.bookings.countDocuments({}), "v2", db.bookings.countDocuments({"pricing.model":"3j-v2"}), "payments", db.payments.countDocuments({}))' >> "$LOG" 2>&1
done
step "done"
