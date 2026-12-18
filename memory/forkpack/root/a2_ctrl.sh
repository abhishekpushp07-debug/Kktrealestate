#!/bin/bash
# Control arm: phase-a2 code with NO Powerful traffic (--fin 0) — separates "new code" from "new screens' load".
cd /app/backend; O=/app/memory/qa/phaseA2/lab
for i in 1 2; do
  [ -f $O/ab_ctrl_$i.json ] && continue
  timeout 2700 python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume \
    --workers 1 --steps 10,25 --secs 300 --fin 0 --backend /root/lab_tree_phase-a2/backend \
    --label "A2 control (phase-a2, no Powerful traffic) run $i" --out $O/ab_ctrl_$i.md > /root/a2lab_ctrl_$i.log 2>&1
done
python3 tools/lab/ab_pool.py $O before,ctrl all > $O/pooled_control.md
echo DONE > /root/a2ctrl.done
