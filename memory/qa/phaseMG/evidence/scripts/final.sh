#!/bin/bash
# MG final (after the 5th merge): full suites 4x1 sa + rs on the lab worktree of main (preview python = uvicorn 0.27.1), then the matrix alone x3. One run at a time.
cd /root/mg; W=/var/lib/kkt_lab/mg_wt
[ -f full_sa/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $W sa /root/mg/full_sa
[ -f full_rs/done.txt ] || PY=/root/.venv/bin/python /root/ka/shards.sh $W rs /root/mg/full_rs
git -C $W checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
for r in 1 2 3; do m=$([ $r = 2 ] && echo rs || echo sa); [ -f matrix_$r/done ] || RUN=matrix_$r TREE=$W FILES="tests/test_connection_matrix.py" ./runf.sh $m; done
git -C $W checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
echo done > final.done
