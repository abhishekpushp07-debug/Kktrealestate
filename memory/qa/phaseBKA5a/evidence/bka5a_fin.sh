#!/bin/bash
# BKA5a Q-1503: two copies (W, A) of the BKA3c lab copy on the private mongod 27141; the same payments on the website
# (W, :8067) and on the app (A, :8068); FIN golden W ×2 (noise) + A, diff; per-booking demand schedules + Universal.
# bka5a_fin.sh OUTDIR
O=$1; mkdir -p $O; P=27141; M=mongodb://127.0.0.1:$P; SRC=kkt_bka3a_lab
cd /app/backend && set -a && . /app/backend/.env && set +a
export KKT_FAKE_SUPABASE_PORT=8196 KKT_FAKE_SUPABASE_DIR=/var/lib/kkt_lab/bka3a_fsupa KKT_FAKE_STORAGE_PORT=8195 KKT_FAKE_STORAGE_DIR=/var/lib/kkt_lab/bka3a_fsto
cd /root/bka5awt/backend
FS=$(/root/.venv/bin/python -c "from tools import fake_storage as f; print(f.ensure())")
srv() {  # DB PORT
  pkill -f "port $2"; sleep 1
  env SUPABASE_URL= SUPABASE_SERVICE_ROLE_KEY= KKT_SUPABASE_URL= KKT_SUPABASE_KEY= ERP_PUBLIC_URL= KKT_STORAGE_URL=$FS KKT_STORAGE_GUARD=1 \
    MONGO_URL=$M DB_NAME=$1 KKT_PREVIEW_DB=$1 KKT_SRC_DB=$1 KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
    BACKUP_ENABLED=0 MONGO_MAX_POOL=20 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local \
    nohup /root/.venv/bin/uvicorn server:app --host 127.0.0.1 --port $2 > /var/lib/kkt_lab/bka5a_fin_$2.log 2>&1 &
  for i in $(seq 200); do curl -s -m 5 localhost:$2/api/health | grep -q '"done":true' && break; sleep 3; done
  echo "up $2 $1 $(curl -s localhost:$2/api/health | grep -o '"build":"[^"]*"')"
}
export MONGO_URL=$M LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
PY=/root/.venv/bin/python
AR=/var/lib/kkt_lab/b5af.archive; mongodump --uri=$M --db=$SRC --archive=$AR --quiet  # one moment, restored twice
for X in w a; do mongorestore --uri=$M --archive=$AR --quiet --drop --nsFrom="$SRC.*" --nsTo="kkt_fingold_b5a$X.*"; done; rm -f $AR
srv kkt_fingold_b5aw 8067; srv kkt_fingold_b5aa 8068
$PY tools/lab/bka5a_fin.py pay --base http://127.0.0.1:8067 --db kkt_fingold_b5aw --via web --out $O/w.json
$PY tools/lab/bka5a_fin.py pay --base http://127.0.0.1:8068 --db kkt_fingold_b5aa --via app --out $O/a.json
sleep 20  # the background letters land
for X in w a; do PORT=$([ $X = w ] && echo 8067 || echo 8068)
  $PY tools/lab/bka5a_fin.py universal --base http://127.0.0.1:$PORT --db kkt_fingold_b5a$X --out $O/$X.json; done
$PY tools/fin_golden.py --base http://127.0.0.1:8067 --db kkt_fingold_b5aw --out $O/fin_w.json.gz > $O/fin_w.log 2>&1
$PY tools/fin_golden.py --base http://127.0.0.1:8067 --db kkt_fingold_b5aw --out $O/fin_w2.json.gz > $O/fin_w2.log 2>&1
$PY tools/fin_golden.py --base http://127.0.0.1:8068 --db kkt_fingold_b5aa --out $O/fin_a.json.gz > $O/fin_a.log 2>&1
$PY tools/golden.py noise $($PY -c "import sys;sys.path.insert(0,'tools');import fin_golden as f;print(f.wrapped('$O/fin_w.json.gz'), f.wrapped('$O/fin_w2.json.gz'))") $O/fin_noise.json
$PY tools/fin_golden.py --diff $O/fin_w.json.gz $O/fin_a.json.gz --noise $O/fin_noise.json > $O/fin_diff.txt 2>&1; echo "fin rc=$?" >> $O/fin_diff.txt
$PY tools/lab/bka5a_fin.py fin $O/fin_w.json.gz $O/fin_a.json.gz $O/fin_w2.json.gz $O/w.json $O/a.json > $O/fin_cmp.json; echo "fin_cmp rc=$?" >> $O/fin_cmp.json
$PY tools/lab/bka5a_fin.py cmp $O/w.json $O/a.json > $O/cmp.json; echo "cmp rc=$?" >> $O/cmp.json
for X in w a; do R1_BASE=http://localhost DB_NAME=kkt_fingold_b5a$X $PY -m tools.r1_tieout --db kkt_fingold_b5a$X > $O/r1_$X.txt 2>&1; echo "rc=$?" >> $O/r1_$X.txt; done
pkill -f "port 8067"; pkill -f "port 8068"
for X in w a; do mongosh --port $P --quiet --eval "db.getSiblingDB('kkt_fingold_b5a$X').dropDatabase()" > /dev/null; done
echo DONE > $O/done
