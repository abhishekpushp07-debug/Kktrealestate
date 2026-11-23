#!/usr/bin/env bash
# Simulated production start: ONLY git-tracked backend files, minus any docs/ folder and every binary
# (*.ttf *.png *.jpg *.pdf *.gz), served by uvicorn against an EMPTY scratch DB with a production ERP_PUBLIC_URL.
# Usage: bash tools/sim_prod.sh <port> <scratch_db> <strip|full> <log>
set -u
PORT=$1; DB=$2; MODE=$3; LOG=$4
DEST=/tmp/simprod_$MODE
rm -rf "$DEST" && mkdir -p "$DEST/backend"
cd /app
if [ "$MODE" = strip ]; then
  git ls-files backend | grep -vE '(^|/)docs/' | grep -viE '\.(ttf|png|jpg|jpeg|pdf|gz)$' > /tmp/simprod_files
else
  git ls-files backend > /tmp/simprod_files
fi
rsync -a --files-from=/tmp/simprod_files /app "$DEST/" 2>/dev/null
cp /app/backend/.env "$DEST/backend/.env"  # production gets its env from the platform; values never printed
echo "files: $(wc -l < /tmp/simprod_files)  ttf: $(find "$DEST" -name '*.ttf' | wc -l)  docs/: $(find "$DEST" -type d -name docs | wc -l)" > "$LOG"
set -a; . /app/backend/.env; set +a
mongosh -quiet "$MONGO_URL" --eval "db.getSiblingDB('$DB').dropDatabase()" >/dev/null 2>&1
cd "$DEST/backend"
DB_NAME=$DB ERP_PUBLIC_URL=https://www.billpe.com KKT_JOB_SETTLE_S=86400 \
  nohup python -m uvicorn server:app --host 127.0.0.1 --port "$PORT" >> "$LOG" 2>&1 &
echo $! > "/tmp/simprod_$MODE.pid"
