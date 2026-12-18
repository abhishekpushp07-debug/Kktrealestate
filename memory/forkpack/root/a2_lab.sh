#!/bin/bash
# A2 P5: ONE pooled quiet-window lab for Q-128 + Q-135. before = live baseline 45a4bc4 (no Powerful: --fin 0),
# after = tag phase-a2 with FIN-1…5 + CUS-1…5 in the mix. 300 s steps at 10 and 25 users, alternating pairs,
# until every screen has n >= 150 in each arm it runs in (max 5 pairs). Nothing else CPU-heavy runs meanwhile.
cd /app/backend
O=/app/memory/qa/phaseA2/lab; mkdir -p $O
for R in 45a4bc4 phase-a2; do
  W=/root/lab_tree_$R
  [ -d $W ] || { git -C /app worktree add -q -f $W $R && cp .env $W/backend/.env; }
done
for i in 1 2 3 4 5; do
  for arm in before after; do
    [ -f $O/ab_${arm}_$i.json ] && continue
    if [ $arm = before ]; then X="--fin 0 --backend /root/lab_tree_45a4bc4/backend"; else X="--fin 20 --cus --backend /root/lab_tree_phase-a2/backend"; fi
    timeout 2700 python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume \
      --workers 1 --steps 10,25 --secs 300 $X --label "A2 pooled $arm run $i" --out $O/ab_${arm}_$i.md > /root/a2lab_${arm}_$i.log 2>&1
  done
  python3 tools/lab/ab_pool.py $O before,after all > $O/pooled.md
  python3 - <<'P' && break
import glob, json, sys
n = {}
for f in glob.glob("/app/memory/qa/phaseA2/lab/ab_*.json"):
    arm = f.split("ab_")[1].split("_")[0]
    for s in json.load(open(f)):
        for k, v in (s.get("screens_raw") or {}).items():
            n[(arm, s["users"], k)] = n.get((arm, s["users"], k), 0) + len(v)
low = {k: v for k, v in n.items() if v < 150}
print("lowest", sorted(n.items(), key=lambda x: x[1])[:6])
sys.exit(0 if n and not low else 1)
P
done
echo DONE > /root/a2lab.done
