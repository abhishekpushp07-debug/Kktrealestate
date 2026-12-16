#!/bin/bash
# BKA-LIFE L3 lab (transfer, swap, complete, refunds), each part on a NEW fresh copy of the preview DB (private mongod 27141, read once):
#   twins (Q-1570, Q-1572) | races (Q-1571: transfer + refund pay) | races_complete (Q-1571: complete) | p5 (Q-1574 + JRN-1029 deny) | lock (JRN-1028) | fin (Q-1573) | speed (Q-1575 x3)
# bkal3_run.sh OUTDIR PART...   (repo copy: memory/qa/phaseBKALIFE/lab/)
O=$1; shift; mkdir -p $O; T=$(cd $(dirname $0) && pwd)
cd /root/bkal3wt/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python; B=http://127.0.0.1:8092; D=kkt_bka3a_lab
fresh() { pkill -f "port 8092"; bash $T/bka3a_srv.sh copy && bash $T/bka3a_srv.sh srv server 8092 /root/bkal3wt; }
for P in "$@"; do
  case $P in
    fin) pkill -f "port 8092"; bash $T/bka3a_srv.sh copy > $O/up_fin.log 2>&1
      bash $T/bkal3_fin.sh $O/fin > $O/fin_run.log 2>&1 ;;
    twins) fresh > $O/up_twins.log 2>&1
      $PY tools/lab/bkal3_lab.py --base $B --db $D --out $O/twins.json --part twins > $O/twins.txt 2>&1 ;;
    races) fresh > $O/up_races.log 2>&1
      $PY tools/lab/bkal3_lab.py --base $B --db $D --out $O/races.json --part races > $O/races.txt 2>&1 ;;
    races_complete) fresh > $O/up_races_complete.log 2>&1
      $PY tools/lab/bkal3_lab.py --base $B --db $D --out $O/races_complete.json --part races_complete > $O/races_complete.txt 2>&1 ;;
    speed) fresh > $O/up_speed.log 2>&1
      for i in 1 2 3; do $PY tools/lab/bkal3_speed.py --base $B --db $D --out $O/speed_$i.json --secs 60 2>&1 | tail -1 > $O/speed_$i.txt; done ;;
    p5) fresh > $O/up_p5.log 2>&1
      $PY tools/lab/bkal3_lab.py --base $B --db $D --out $O/p5.json --part p5 > $O/p5.txt 2>&1 ;;
    lock) fresh > $O/up_lock.log 2>&1
      $PY tools/lab/bkal3_lab.py --base $B --db $D --out $O/lock.json --part lock > $O/lock.txt 2>&1 ;;
  esac
  echo "$P DONE $(date -u +%T)" >> $O/steps.txt
done
pkill -f "port 8092"; bash $T/bka3a_srv.sh down > /dev/null 2>&1; echo "ALL DONE $(date -u +%T)" >> $O/steps.txt
