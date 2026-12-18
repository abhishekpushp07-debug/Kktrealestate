#!/bin/bash
# R4: ONE final pooled quiet-window lab. before = live 45a4bc4 (--fin 0), after = phase-a2-rc (FIN + CUS in the mix).
# 300 s steps at 10 and 25 users, alternating pairs, 15 pairs (rare screens need them). Resumes after a pod restart.
cd /app/backend
O=/app/memory/qa/phaseA2/lab_r4; mkdir -p $O
for i in $(seq 1 15); do
  for arm in before after; do
    [ -f $O/ab_${arm}_$i.json ] && continue
    if [ $arm = before ]; then X="--fin 0 --backend /root/lab_tree_45a4bc4/backend"; else X="--fin 20 --cus --backend /root/lab_tree_phase-a2-rc/backend"; fi
    timeout 2700 python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume \
      --workers 1 --steps 10,25 --secs 300 $X --label "R4 pooled $arm run $i" --out $O/ab_${arm}_$i.md > /root/r4lab_${arm}_$i.log 2>&1
  done
  python3 tools/lab/ab_pool.py $O before,after all > $O/pooled.md
done
echo DONE > /root/r4lab.done
