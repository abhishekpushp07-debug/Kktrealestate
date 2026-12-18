#!/bin/bash
# Q-284 extra rounds 3..4 (interleaved main/cm, sa/rs) after chainB
while [ ! -f /root/cm/fix/chainB.done ]; do sleep 20; done
cd /root/cm
for i in 3 4; do for m in sa rs; do for side in main cm; do
  R=fr_${i}_${m}_$side; [ $side = main ] && T=/app || T=/root/cmwt
  [ -f fix/$R/done ] || CMTRACE=1 RUN=$R TREE=$T FILES="/root/cm/test_cm_fresh.py" ./runf.sh $m -rA -s -p tests.conftest -c pytest.ini --rootdir $T/backend
  echo "$(date -u +%T) $R $(grep -E 'passed|failed' fix/$R/result.txt | tail -1)" >> fix/chainA.log
done; done; done
echo done > fix/chainC.done
