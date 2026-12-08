#!/bin/bash
# OA2-r4: bisect the shard-3 prefix that makes test_heal_writes_nothing_when_ledger_lines_disagree fail. bis.sh NAME FROM TO [TREE]
cd /root/oa2r4; L=$(sed -n "$2,$3p" full_sa/shard_3.txt | tr '\n' ' ')
RUN=$1 TREE=${4:-/root/oa2r4wt} FILES="$L tests/test_phase5s_s4_nightly_heal.py" ./runf.sh sa > /dev/null 2>&1
echo "$1 [$2-$3] $(grep -E 'passed|failed' $1/result.txt | tail -1) $(grep -c 'FAILED.*nightly_heal' $1/result.txt)"
