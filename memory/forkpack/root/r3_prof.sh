#!/bin/bash
# R3: 10-user profile, identical traffic (--fin 0), before = live 45a4bc4, after = 514eeb3; alternating pairs
cd /app/backend; set -a && . ./.env && set +a
O=/root/kkt_qa_archive/phase-a2/r3; mkdir -p $O
for pair in $(seq 1 ${PAIRS:-3}); do
  for arm in before after; do
    [ -f $O/${arm}_$pair.prof.json ] && continue
    B=/root/lab_tree_45a4bc4/backend; [ $arm = after ] && B=/root/lab_tree_r3/backend
    KKT_LAB_APP=r3_prof_app:app KKT_LAB_PATH=/root/r3prof R3_OUT=$O/${arm}_$pair.prof.json timeout 1200 \
      python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume --workers 1 \
      --steps 10 --secs 300 --fin 0 --label "r3 $arm $pair" --out $O/${arm}_$pair --backend $B > $O/${arm}_$pair.log 2>&1
  done
done
echo DONE > $O/done
