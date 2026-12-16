#!/bin/bash
# PDF1: the BKA3a lab copy (private mongod 27141); before = phase-bw1r (:8067), after = pdf1 (:8068) on the same copy.
# Q-1550 same, Q-1552 speed, Q-1551 website-only control ×3 per side, crash last. pdf1_run.sh OUTDIR [PARTS]
O=$1; mkdir -p $O; P=27141; M=mongodb://127.0.0.1:$P; SRC=kkt_bka3a_lab
cd /app/backend && set -a && . /app/backend/.env && set +a
export KKT_FAKE_SUPABASE_PORT=8196 KKT_FAKE_SUPABASE_DIR=/var/lib/kkt_lab/bka3a_fsupa KKT_FAKE_STORAGE_PORT=8195 KKT_FAKE_STORAGE_DIR=/var/lib/kkt_lab/bka3a_fsto
cd /root/pdf1wt/backend
FS=$(/root/.venv/bin/python -c "from tools import fake_storage as f; print(f.ensure())")
srv() {  # WT PORT
  pkill -f "port $2"; sleep 2; pkill -9 -f "port $2"; sleep 1
  (cd $1/backend && env SUPABASE_URL= SUPABASE_SERVICE_ROLE_KEY= KKT_SUPABASE_URL= KKT_SUPABASE_KEY= ERP_PUBLIC_URL= KKT_STORAGE_URL=$FS KKT_STORAGE_GUARD=1 \
    MONGO_URL=$M DB_NAME=$SRC KKT_PREVIEW_DB=$SRC KKT_SRC_DB=$SRC KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
    BACKUP_ENABLED=0 MONGO_MAX_POOL=20 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local \
    nohup /root/.venv/bin/uvicorn server:app --host 127.0.0.1 --port $2 > /var/lib/kkt_lab/pdf1_$2.log 2>&1 &)
  for i in $(seq 200); do curl -s -m 5 localhost:$2/api/health | grep -q '"done":true' && break; sleep 3; done
  echo "up $2 $(curl -s localhost:$2/api/health | grep -o '"build":"[^"]*"')"
}
export MONGO_URL=$M LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PYTHONPATH=/root/pdf1wt/backend/tools/lab:/root/pdf1wt/backend
PY=/root/.venv/bin/python
bash /root/ka/tools/bka3a_srv.sh copy > $O/up.log 2>&1
srv /root/bw1rwt 8067 >> $O/up.log
srv /root/pdf1wt 8068 >> $O/up.log
for X in ${2:-"same speed q1551 crash"}; do
  if [ $X = hold ]; then sleep 1500
  elif [ $X = nodocs ]; then
    for SIDE in 8067 8068; do
      $PY /root/ka/tools/pdf1/bka5b_speed.py --web-only --no-docs --base http://127.0.0.1:$SIDE --db $SRC --out $O/nodocs_$SIDE.json > $O/nodocs_$SIDE.txt 2>&1
    done
  elif [ $X = pvb ]; then
    bash /root/ka/tools/pdf1/cpu_sample.sh $O/cpu.log & CS=$!
    for T in 1 2 3; do
      for SIDE in 8067 8068; do
        echo "$(date -u +%T) START pvb $SIDE $T" >> $O/cpu.log
        $PY /root/ka/tools/pdf1/bka5b_speed.py --pdf-vs-browse --base http://127.0.0.1:$SIDE --db $SRC --out $O/pvb_${SIDE}_$T.json > $O/pvb_${SIDE}_$T.txt 2>&1
      done
    done
    kill $CS
  elif [ $X = q1551 ]; then
    for T in 1 2 3; do
      for SIDE in 8067 8068; do
        $PY /root/ka/tools/pdf1/bka5b_speed.py --web-only --base http://127.0.0.1:$SIDE --db $SRC --out $O/q1551_${SIDE}_$T.json > $O/q1551_${SIDE}_$T.txt 2>&1
      done
    done
  else
    $PY tools/lab/pdf1_lab.py $X --a http://127.0.0.1:8067 --b http://127.0.0.1:8068 --db $SRC --out $O/$X.json > $O/$X.txt 2>&1
  fi
  echo "$X $(date -u +%T)" >> $O/steps.txt
done
pkill -f "port 8067"; pkill -f "port 8068"; sleep 5; pkill -9 -f "port 806[78]"; bash /root/ka/tools/bka3a_srv.sh down > /dev/null 2>&1
echo "ALL DONE $(date -u +%T)" >> $O/steps.txt
