#!/bin/bash
# full_rs had 2 failures (a3 race status, b2 cursor count): rerun both ALONE in rs, cm vs main interleaved x3
while [ ! -f /root/cm/fix/chainC.done ]; do sleep 20; done
cd /root/cm
F="tests/test_a3_status.py::test_race_status_changes_and_bookings_on_the_same_flats tests/test_b2_history.py::test_cursor_pages_ordered_no_overlap_and_count_agrees"
for i in 1 2 3; do for side in cm main; do
  R=flk_${i}_$side; [ $side = main ] && T=/app || T=/root/cmwt
  [ -f fix/$R/done ] || RUN=$R TREE=$T FILES="$F" ./runf.sh rs -rA
  echo "$(date -u +%T) $R $(grep -E 'passed|failed' fix/$R/result.txt | tail -1)" >> fix/chainA.log
done; done
echo done > fix/chainD.done
