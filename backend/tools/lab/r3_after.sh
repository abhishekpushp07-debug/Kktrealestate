#!/bin/bash
# Release-3 gate, after the suites: speed pass 2 (n 400/arm), Q-169 history index build at 1 M audit rows on this
# build, and a release-2 control boot (which collections release-2 itself touches on every boot). Usage: OUTDIR
cd /app/backend; set -a && . ./.env && set +a
G=$1
until grep -q "R3 GATE DONE" $G/steps.txt 2>/dev/null; do sleep 60; done
[ -d /tmp/wt_r2 ] || { git -C /app worktree prune; git -C /app worktree add -f /tmp/wt_r2 phase-release-2 > /dev/null 2>&1; }
cp .env /tmp/wt_r2/backend/.env
timeout 6000 python tools/lab/r3_speed_ab.py --r1 /tmp/wt_r2/backend --cur /app/backend --rounds 40 --out $G/speed2.txt > $G/speed2.log 2>&1
pkill -f "port 804[12]"; for d in kkt_r3ab_r2 kkt_r3ab_cur; do mongosh --quiet "$MONGO_URL/$d" --eval 'db.dropDatabase()' > /dev/null; done
bash tools/lab/b2_q169.sh $G/q169 > $G/q169_run.log 2>&1
DST=kkt_r3_ctl; PORT=8079; O=$G/control; mkdir -p $O
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop
H='print(JSON.stringify(db.runCommand({dbHash:1}).collections))'
boot() { (cd /tmp/wt_r2/backend && DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > $1 2>&1 &)
  for i in $(seq 1 150); do grep -q "background tasks complete" $1 && break; sleep 2; done; sleep 5; pkill -f "port $PORT"; sleep 2; }
boot $O/boot1.log; mongosh --quiet "$MONGO_URL/$DST" --eval "$H" > $O/h1.json
boot $O/boot2.log; mongosh --quiet "$MONGO_URL/$DST" --eval "$H" > $O/h2.json
python3 -c "import json; a=json.load(open('$O/h1.json')); b=json.load(open('$O/h2.json')); print('release-2 second boot changes:', sorted(c for c in set(a)|set(b) if a.get(c)!=b.get(c)))" > $O/control.txt
mongosh --quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null
echo "R3 AFTER DONE $(date -u +%T)" >> $G/steps.txt
