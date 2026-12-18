#!/bin/bash
# 12.2.1 gate (root's lighter rule): migrations together on a fresh preview copy (candidate starts twice), FIN 41 laws
# main vs candidate once, then ONE full sa + ONE full rs (shards.sh, resumable per shard). Steps in /root/g1221/<sha>/steps.txt.
T=/root/cnt1wt; SHA=$(git -C $T rev-parse --short HEAD); O=/root/g1221/$SHA; mkdir -p $O /var/lib/kkt_lab
B=/root/cnt1lab/bka3a_srv.sh; PYB=/root/.venv/bin/python
step() { echo "$1 $(date -u +%T) $2" >> $O/steps.txt; }
done_() { grep -q "^$1 " $O/steps.txt 2>/dev/null; }
cd $T/backend; set -a; . /app/backend/.env; set +a
lab() { env MONGO_URL=mongodb://127.0.0.1:27141 DB_NAME=kkt_bka3a_lab LAB_DB=kkt_bka3a_lab PYTHONPATH=$T/backend:$T/backend/tools/lab "$@"; }
migs() { mongosh --port 27141 --quiet kkt_bka3a_lab --eval 'db.migrations.find({step:{$in:["trf1r_flat_display","cnt1_unit_counts"]}},{_id:0,step:1,version:1,done_at:1}).toArray()' > $1 2>&1; }
books() { mongosh --port 27141 --quiet kkt_bka3a_lab --eval 'db.bookings.find({$or:[{booking_no:{$in:["BK-2627-3380","BK-2627-3381"]}},{booking_number:{$in:["BK-2627-3380","BK-2627-3381"]}}]},{_id:0,booking_no:1,booking_number:1,"flat_snapshot.flat_number":1}).toArray()' > $1 2>&1; }
if ! done_ mig; then
  bash $B copy > $O/mig_copy.log 2>&1
  migs $O/mig0.txt; books $O/books0.txt
  lab $PYB tools/lab/cnt1_count.py --db kkt_bka3a_lab --out $O/count_before.json > /dev/null 2>&1
  lab $PYB tools/lab/trf1r_lab.py dry > $O/trf1r_before.txt 2>&1
  for n in 1 2; do
    bash $B srv server 8092 $T >> $O/mig_srv.log 2>&1
    grep -hE '\[cnt1\]|trf1r|flat_display' /var/lib/kkt_lab/bka3a_srv_8092.log > $O/start$n.log
    curl -s http://127.0.0.1:8092/api/health > $O/health$n.json; migs $O/mig$n.txt
    pkill -f "uvicorn.*port 8092"; sleep 3
  done
  lab $PYB tools/lab/cnt1_count.py --db kkt_bka3a_lab --out $O/count_after.json > /dev/null 2>&1
  lab $PYB tools/lab/trf1r_lab.py dry > $O/trf1r_after.txt 2>&1; books $O/books_after.txt
  step mig
fi
if ! done_ fin; then
  bash $B copy > $O/fin_copy.log 2>&1; W=$T OLD=/app bash $T/memory/qa/release12/lab/trf1_fin.sh $O/fin > $O/fin.log 2>&1; pkill -f "port 806[789]"
  step fin "$(tail -1 $O/fin/fin_diff.txt 2>/dev/null | cut -c1-120)"
fi
mongosh --port 27141 --quiet --eval 'db.adminCommand({shutdown:1,force:true})' >/dev/null 2>&1
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=$PYB
for M in sa rs; do
  done_ $M && continue
  S=$O/$M; mkdir -p $S; bash /root/ka/shards.sh $T $M $S >> $S/run.out 2>&1
  git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
  [ -f $S/done.txt ] || exit 1
  step $M "$(cat $S/shard_*.result.txt | grep -hE 'passed|failed' | tr '\n' '|') FAILED: $(grep -h '^FAILED' $S/shard_*.log | cut -c1-110 | tr '\n' ';')"
done; step ALLDONE
