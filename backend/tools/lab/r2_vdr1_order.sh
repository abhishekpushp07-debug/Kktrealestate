#!/bin/bash
# Release-2 fix 1 proof: v_d_r1 in suite order (after 3v_c, 3v_d), 10 runs, -n 1. Usage: tools/lab/r2_vdr1_order.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
for i in $(seq 1 10); do
  pkill -f "port 8021"; sleep 1
  r=$(timeout 900 python -m pytest tests/test_phase3v_c.py tests/test_phase3v_d.py tests/test_phase3v_d_r1.py -n 1 -p no:cacheprovider -q -rfE 2>&1 | grep -E "passed|failed|^FAILED" | tail -3 | tr '\n' ' ')
  echo "$i $r" >> $O/vdr1_suite_order_10.log
done
echo DONE >> $O/vdr1_suite_order_10.log
