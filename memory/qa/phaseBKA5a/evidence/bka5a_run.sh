#!/bin/bash
# BKA5a lab, each part on a fresh copy: fin (Q-1503) + twins (Q-1500, PIN, reads/P5 Q-1504) | races (Q-1501/1502, lock) | speed (Q-1505 ×3)
# bka5a_run.sh OUTDIR PART...
O=$1; shift; mkdir -p $O; T=/root/ka/tools
cd /root/bka5awt/backend && set -a && . /app/backend/.env && set +a && export MONGO_URL=mongodb://127.0.0.1:27141 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python; B=http://127.0.0.1:8092; D=kkt_bka3a_lab
fresh() { pkill -f "port 8092"; bash $T/bka3a_srv.sh copy && bash $T/bka3a_srv.sh srv server 8092 /root/bka5awt; }
for P in "$@"; do
  case $P in
    fin) bash $T/bka5a_fin.sh $O/fin > $O/fin_run.log 2>&1 ;;
    twins) fresh > $O/up_twins.log 2>&1
      $PY tools/lab/bka5a_lab.py --base $B --db $D --out $O/twins.json --part twins > $O/twins.txt 2>&1 ;;
    races) fresh > $O/up_races.log 2>&1
      $PY tools/lab/bka5a_lab.py --base $B --db $D --out $O/races.json --part races > $O/races.txt 2>&1 ;;
    speed) fresh > $O/up_speed.log 2>&1
      for i in 1 2 3; do $PY tools/lab/bka5a_speed.py --base $B --db $D --out $O/speed_$i.json --secs 60 2>&1 | tail -1 > $O/speed_$i.txt; done ;;
    speed4) fresh > $O/up_speed4.log 2>&1
      $PY tools/lab/bka5a_speed.py --base $B --db $D --out $O/speed_4.json --secs 60 2>&1 | tail -1 > $O/speed_4.txt ;;
  esac
  echo "$P DONE $(date -u +%T)" >> $O/steps.txt
done
pkill -f "port 8092"; bash $T/bka3a_srv.sh down > /dev/null 2>&1; echo "ALL DONE $(date -u +%T)" >> $O/steps.txt
