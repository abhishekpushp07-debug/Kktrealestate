#!/bin/bash
[ -f /root/r8/HOLD ] && { echo "HOLD $(date -u +%T)" >> /root/r8/lab/steps.txt; exit 0; }
# R8 lab part (private mongods, scratch copies only; frozen main /app vs phase-release-7). Resumable. Usage: lab_gate.sh
# shuf: full suite, one shuffled order (seed 8) · mx1..3: connection matrix alone · q252_1..3 + burst + flood: owner-app load on the
# volume copy (1 worker, as production) · bench + fr_*: Q-284 flush + booking-to-Home, R7 vs main · pip: clean install + pip check
O=/root/r8/lab; mkdir -p $O; cd /root/r8
step() { grep -q "^STEP $1 DONE" $O/steps.txt 2>/dev/null; }
mark() { echo "STEP $1 DONE $(date -u +%T) $2" >> $O/steps.txt; }
restore() { git -C /app checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null; }
R7=/var/lib/kkt_lab/wt_phase-release-7; L=/app/backend/tools/lab
export PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local
step shuf || { mkdir -p $O/shuf; (cd /app/backend && find tests -name "test_*.py" | sort) > $O/shuf/files.txt
  python3 -c "
import random; fs=open('$O/shuf/files.txt').read().split(); random.Random(8).shuffle(fs)
open('$O/shuf/shard_1.txt','w').write('\n'.join(fs)+'\n'); [open(f'$O/shuf/shard_{i}.txt','w').write('') for i in (2,3,4)]"
  PY=/root/.venv/bin/python /root/ka/shards.sh /app sa $O/shuf; restore; mark shuf "$(grep -E 'passed|failed' $O/shuf/shard_1.result.txt | tail -1)"; }
for i in 1 2 3; do step mx$i || {
  while [ "$(date -u +%H%M)" -ge 1825 ] && [ "$(date -u +%H%M)" -le 1830 ]; do sleep 30; done  # never start at 18:25–18:30
  mkdir -p $O/mx$i; echo tests/test_connection_matrix.py > $O/mx$i/files.txt
  PY=/root/.venv/bin/python /root/ka/shards.sh /app sa $O/mx$i; restore; mark mx$i "$(grep -E 'passed|failed' $O/mx$i/shard_*.result.txt | tail -1)"; }; done
. /root/r8/lab.sh; O=/root/r8/lab; mongo_up
for n in q252_1 q252_2 q252_3 burst flood; do step $n && continue
  fresh kkt_r8_oa; srv /app kkt_r8_oa 8062 1 > /dev/null; sleep 10
  case $n in
    q252_*) (cd /app/backend && MONGO_URL=$LURL timeout 3000 $BASEPY /root/oa2r1/q252_only.py --base http://127.0.0.1:8062 --db kkt_r8_oa --secs 60 --out $O/$n.json > $O/$n.log 2>&1);;
    burst) (cd /app/backend && MONGO_URL=$LURL timeout 1800 $BASEPY $L/oa2r4_burst.py --base http://127.0.0.1:8062 --db kkt_r8_oa --out $O/$n.json > $O/$n.log 2>&1);;
    flood) (cd /app/backend && MONGO_URL=$LURL timeout 1800 $BASEPY $L/oa2r5_flood.py flood --base http://127.0.0.1:8062 --db kkt_r8_oa --secs 30 --out $O/$n.json > $O/$n.log 2>&1);;
  esac
  pkill -f "port 8062"; sleep 3; mark $n "$(tail -c 300 $O/$n.log | tr '\n' ' ')"; done
step oahealth || { fresh kkt_r8_oa; env | grep -c "^OWNER_APP_\|^SITEPE_" > $O/oahealth.txt  # 0 = none of them set
  srv /app kkt_r8_oa 8062 1 > /dev/null; sleep 10
  for p in /api/health /api/owner-app/v1/health /api/openapi.json; do echo "$p $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8062$p)" >> $O/oahealth.txt; done
  echo "server log ERROR/Traceback lines: $(grep -ciE 'traceback|\berror\b' $O/srv_8062.log 2>/dev/null)" >> $O/oahealth.txt
  pkill -f "port 8062"; sleep 3; mark oahealth "$(tr '\n' ' ' < $O/oahealth.txt)"; }
mongosh "$LURL/kkt_r8_oa" --quiet --eval 'db.dropDatabase()' > /dev/null; mongo_down
step bench || { mkdir -p $O/bench; sed -e 's#O=/root/cm/fix/bench#O=/root/r8/lab/bench#; s#for side in main cm cmowners#for side in r7 main#' \
  -e "s#case \$side in main) T=/app; M=ctx;; cm) T=/root/cmwt; M=ctx;; cmowners) T=/root/cmwt; M=owners;; esac#case \$side in r7) T=$R7; M=ctx;; main) T=/app; M=ctx;; esac#" \
  -e 's#kkt_cm_bench#kkt_r8_bench#g; s#cm_bench#r8_bench#g' /root/cm/fix/bench.sh > $O/bench.sh; bash $O/bench.sh; mark bench; }
for i in 1 2 3; do for m in sa rs; do for side in r7 main; do
  R=fr_${i}_${m}_$side; [ $side = main ] && T=/app || T=$R7
  [ -f $O/$R/done ] || CMTRACE=1 RUN=$R TREE=$T FILES="/root/cm/test_cm_fresh.py" ./cmrunf.sh $m -rA -s -p tests.conftest -c pytest.ini --rootdir $T/backend
  restore; done; done; done; step fresh || mark fresh
step pip || { rm -rf /var/lib/kkt_lab/r8venv; python3 -m venv /var/lib/kkt_lab/r8venv
  /var/lib/kkt_lab/r8venv/bin/pip install -q -r /app/backend/requirements.txt > $O/pip_install.log 2>&1; echo "install EXIT $?" >> $O/pip_install.log
  /var/lib/kkt_lab/r8venv/bin/pip check > $O/pip_check.log 2>&1; echo "check EXIT $?" >> $O/pip_check.log
  /var/lib/kkt_lab/r8venv/bin/python -c "import uvicorn, fastapi, motor; print(uvicorn.__version__, fastapi.__version__)" >> $O/pip_check.log 2>&1
  rm -rf /var/lib/kkt_lab/r8venv; mark pip "$(tail -2 $O/pip_check.log | tr '\n' ' ')"; }
echo "R8 LAB DONE $(date -u +%T)" >> $O/steps.txt
