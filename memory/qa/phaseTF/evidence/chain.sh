#!/bin/bash
# A control: matrix test alone, interleaved pre-TF (95ea52b) / main, rs and sa, 3 each
cd /root/tf/ctl
T="tests/test_connection_matrix.py::test_connection_matrix_all_green"
for i in 1 2 3; do for m in rs sa; do for side in pre main; do
  R=${i}_${m}_${side}; [ -f $R/done ] && continue
  [ $side = pre ] && TREE=/root/tf/ctl/pre || TREE=/app
  echo "$(date -u +%T) start $R" >> chain.log
  RUN=$R TREE=$TREE FILES="$T" ./run.sh $m -rA
  cp $TREE/memory/qa/phase2/connection_matrix.md $R/connection_matrix_out.md
  [ $side = main ] && git -C /app checkout -- memory/qa/phase2/connection_matrix.md
  echo "$(date -u +%T) end $R $(grep -E 'passed|failed' $R/result.txt | tail -1)" >> chain.log
done; done; done
echo done > chain.done
