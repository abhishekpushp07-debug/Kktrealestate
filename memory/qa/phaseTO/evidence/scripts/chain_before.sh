#!/bin/bash
# TO proof runs on the to tree (before = main af26941; after = the fix). ./chain_before.sh TAG
T=$1; cd /root/to; H=tests/test_phase5s_s4_nightly_heal.py; TRIO="tests/test_mc2_company.py tests/test_oa2r1_cold_gate.py $H"
cp /root/to/test_zz_sleep.py /root/towt/backend/tests/test_zz_sleep.py
for m in sa rs; do for r in 1 2 3; do n=${T}_trio_${m}_$r; [ -f $n/done ] || RUN=$n TREE=/root/towt FILES="$TRIO" ./runf.sh $m > /dev/null 2>&1; echo "$n: $(grep -E 'passed|failed' $n/result.txt | tail -1)" >> /root/to/proof_$T.txt; done; done
for r in 1 2 3; do n=${T}_alone_sa_$r; [ -f $n/done ] || RUN=$n TREE=/root/towt FILES="$H" ./runf.sh sa > /dev/null 2>&1; echo "$n: $(grep -E 'passed|failed' $n/result.txt | tail -1)" >> /root/to/proof_$T.txt; done
for r in 1 2 3; do n=${T}_sleep_sa_$r; [ -f $n/done ] || RUN=$n TREE=/root/towt FILES="tests/test_zz_sleep.py $H" ./runf.sh sa -n 0 -p no:randomly > /dev/null 2>&1; echo "$n: $(grep -E 'passed|failed' $n/result.txt | tail -1)" >> /root/to/proof_$T.txt; done
for r in 1 2 3; do n=${T}_sleepn1_sa_$r; [ -f $n/done ] || RUN=$n TREE=/root/towt FILES="tests/test_zz_sleep.py $H" ./runf.sh sa -p no:randomly > /dev/null 2>&1; echo "$n: $(grep -E 'passed|failed' $n/result.txt | tail -1)" >> /root/to/proof_$T.txt; done
rm -f /root/towt/backend/tests/test_zz_sleep.py
echo "DONE $T $(date -u +%T)" >> /root/to/proof_$T.txt
