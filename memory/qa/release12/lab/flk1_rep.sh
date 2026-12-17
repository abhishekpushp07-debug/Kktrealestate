#!/bin/bash
# FLK1: repeat one test file N times (sa harness, own server each): flk1_rep.sh TREE TEST N OUT
T=$1; F=$2; N=$3; O=$4; mkdir -p $O
for i in $(seq 1 $N); do
  timeout 600 bash /root/ka/tools/one_test.sh $T $O/r$i $F > /dev/null 2>&1
  echo "r$i $(date -u +%T) $(grep -hE 'passed|failed' $O/r$i/shard_1.result.txt | tr '\n' ' ')" >> $O/summary.txt
done
echo ALLDONE >> $O/summary.txt
