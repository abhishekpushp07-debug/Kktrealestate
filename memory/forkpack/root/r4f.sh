#!/bin/bash
# R4 (shortened, ~75 min cap): focused alternating pairs, 10 users, 120 s, identical traffic (--fin 0 --focus).
cd /app/backend
O=/app/memory/qa/phaseA2/lab_r4f; mkdir -p $O; END=$(( $(date +%s) + ${CAP:-4500} ))
for i in $(seq 1 12); do
  for arm in before after; do
    [ -f $O/ab_${arm}_$i.json ] && continue
    [ $(date +%s) -gt $END ] && { echo CAP > /root/r4f.done; exit 0; }
    B=/root/lab_tree_45a4bc4/backend; [ $arm = after ] && B=/root/lab_tree_phase-a2-rc/backend
    timeout 1200 python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume \
      --workers 1 --steps 10 --secs 120 --fin 0 --focus --writes 5 --label "R4f $arm $i" --out $O/ab_${arm}_$i.md --backend $B > /root/r4f_${arm}_$i.log 2>&1
  done
  python3 tools/lab/ab_pool.py $O before,after all > $O/pooled.md
done
echo DONE > /root/r4f.done
