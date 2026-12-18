#!/bin/bash
# MG: matrix alone x3 again (run 3 of final.sh crossed 00:00 IST at 18:30 UTC: harness w.today fixed at start -> manual bill due "yesterday" -> 422)
cd /root/mg; W=/var/lib/kkt_lab/mg_wt
for r in 4 5 6; do m=$([ $r = 5 ] && echo rs || echo sa); [ -f matrix_$r/done ] || RUN=matrix_$r TREE=$W FILES="tests/test_connection_matrix.py" ./runf.sh $m; done
git -C $W checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
echo done > matrix2.done
