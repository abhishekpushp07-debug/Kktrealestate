#!/bin/bash
# R12b-K item 4: the suite add-on on main (T22 = /root/r12bkwt): 1 sa + 1 rs + 1 rs with a shuffled order (seed 12).
# Resumable per shard (shards.sh). Run ALONE. First: the item-2 pages add-on (gate1b, re-run after its fix).
grep -q "^STEP boot2 DONE" /root/r12bk/g2/steps.txt 2>/dev/null || bash /root/r12bk/gate_boot2.sh >> /root/r12bk/gate_boot2.log 2>&1
grep -q "^STEP iso_vol2 DONE" /root/r12bk/g2/steps.txt 2>/dev/null || bash /root/r12bk/gate_isovol.sh >> /root/r12bk/gate_isovol.log 2>&1
grep -q "^STEP l22 DONE" /root/r12bk/glaws/steps.txt 2>/dev/null || bash /root/r12bk/gate_laws.sh >> /root/r12bk/gate_laws.log 2>&1
[ -f /root/r12bk/g1b/p02_pages.json ] || bash /root/r12bk/gate1b.sh >> /root/r12bk/gate1b.log 2>&1
T=/root/r12bkwt; SHA=$(git -C $T rev-parse --short HEAD); O=/root/r12bk/suite_$SHA; mkdir -p $O; SEED=12
cd $T/backend; set -a; . /app/backend/.env; set +a
export KKT_LAB_TMP=/var/lib/kkt_lab PYTHONDONTWRITEBYTECODE=1 LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local PY=/root/.venv/bin/python
restore() { git -C $T checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null; }
sumup() { echo "$1 $(date -u +%T) $(cat $O/$1/shard_*.result.txt | grep -hE 'passed|failed' | tr '\n' '|') FAILED: $(grep -h '^FAILED' $O/$1/shard_*.log | cut -c1-110 | tr '\n' ';')" > $O/$1/summary.txt; }
for R in sa rs; do mkdir -p $O/$R; [ -f $O/$R/summary.txt ] || { bash /root/ka/shards.sh $T $R $O/$R >> $O/$R/run.out 2>&1; restore; sumup $R; }; done
mkdir -p $O/shuf; [ -f $O/shuf/shard_4.txt ] || /root/.venv/bin/python -c "
import random; fs=open('$O/sa/files.txt').read().split(); random.Random($SEED).shuffle(fs); n=(len(fs)+3)//4
open('$O/shuf/files.txt','w').write('\n'.join(fs)+'\n'); [open(f'$O/shuf/shard_{i+1}.txt','w').write('\n'.join(fs[i*n:(i+1)*n])+'\n') for i in range(4)]"
echo "seed $SEED" > $O/shuf/seed.txt
[ -f $O/shuf/summary.txt ] || { bash /root/ka/shards.sh $T rs $O/shuf >> $O/shuf/run.out 2>&1; restore; sumup shuf; }
echo "DONE $(date -u +%T)" > $O/done.txt
