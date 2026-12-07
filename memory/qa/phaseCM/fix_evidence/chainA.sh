#!/bin/bash
# CM fix: owner tests rs; matrix alone 5 rs + 5 sa on cm; freshness cm vs main interleaved (2 rounds x sa/rs)
cd /root/cm
M="tests/test_connection_matrix.py::test_connection_matrix_all_green"
[ -f fix/cm_owner_rs/done ] || RUN=cm_owner_rs TREE=/root/cmwt FILES="tests/test_cm_read_model_owner.py tests/test_phase5s_s4_flush_lease.py" ./runf.sh rs -rA
for i in 1 2 3 4 5; do for m in rs sa; do
  R=mx_${i}_$m; [ -f fix/$R/done ] || RUN=$R TREE=/root/cmwt FILES="$M" ./runf.sh $m -rA
  echo "$(date -u +%T) $R $(grep -E 'passed|failed' fix/$R/result.txt | tail -1)" >> fix/chainA.log
done; done
for i in 1 2; do for m in sa rs; do for side in main cm; do
  R=fr_${i}_${m}_$side; [ $side = main ] && T=/app || T=/root/cmwt
  [ -f fix/$R/done ] || CMTRACE=1 RUN=$R TREE=$T FILES="/root/cm/test_cm_fresh.py" ./runf.sh $m -rA -s -p tests.conftest -c pytest.ini --rootdir $T/backend
  echo "$(date -u +%T) $R $(grep -E 'passed|failed' fix/$R/result.txt | tail -1)" >> fix/chainA.log
done; done; done
echo done > fix/chainA.done
