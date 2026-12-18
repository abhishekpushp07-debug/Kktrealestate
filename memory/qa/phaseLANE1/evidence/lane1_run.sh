#!/bin/bash
# LANE1 lab on one fresh copy: BEFORE (phase-bka3c, :8092) and AFTER (lane1, :8093 + :8094) backends on the same copy.
# lane1_run.sh OUTDIR PART...   (lane = Q-1490 ×3 each, alternating | replay | flips | burst)
O=$1; shift; mkdir -p $O; T=/root/ka/tools; B=/root/lanebase; A=/root/lane1wt
cd /app/backend && set -a && . /app/backend/.env && set +a
export MONGO_URL=mongodb://127.0.0.1:27141 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python; D=kkt_bka3a_lab; LAB=$A/backend/tools/lab/lane1_lab.py
bash $T/bka3d_srv.sh copy > $O/up.log 2>&1
mongosh --port 27141 --quiet --eval "db.getSiblingDB('kkt_bka3a_lab').el_codes.deleteMany({})" >> $O/up.log  # lab copy only: the lab sets its own lock codes
bash $T/bka3d_srv.sh srv server 8092 $B >> $O/up.log 2>&1
bash $T/bka3d_srv.sh srv server 8093 $A >> $O/up.log 2>&1
bash $T/bka3d_srv.sh srv server 8094 $A >> $O/up.log 2>&1
run() { (cd $1/backend && PYTHONPATH=$1/backend $PY $LAB "${@:2}"); }
for P in "$@"; do
  case $P in
    lane) for i in 1 2 3; do
        run $B lane --base http://127.0.0.1:8092 --db $D --tree $B --out $O/lane_before_$i.json > $O/lane_before_$i.txt 2>&1
        run $A lane --base http://127.0.0.1:8093 --db $D --tree $A --out $O/lane_after_$i.json > $O/lane_after_$i.txt 2>&1
      done ;;
    replay) run $A replay --base http://127.0.0.1:8092 --after http://127.0.0.1:8093 --db $D --out $O/replay.json > $O/replay.txt 2>&1 ;;
    flips) run $A flips --base http://127.0.0.1:8093 --after http://127.0.0.1:8093 --db $D --out $O/flips.json > $O/flips.txt 2>&1 ;;
    burst) run $A burst --base http://127.0.0.1:8093 --after http://127.0.0.1:8093 --after2 http://127.0.0.1:8094 --db $D --out $O/burst.json > $O/burst.txt 2>&1 ;;
  esac
  echo "$P DONE $(date -u +%T)" >> $O/steps.txt
done
pkill -f "port 8092"; pkill -f "port 8093"; pkill -f "port 8094"; bash $T/bka3d_srv.sh down > /dev/null 2>&1; echo "ALL DONE $(date -u +%T)" >> $O/steps.txt
