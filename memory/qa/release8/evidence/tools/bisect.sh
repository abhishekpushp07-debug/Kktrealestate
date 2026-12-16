#!/bin/bash
# R8 speed bisect for the booking-wizard-grid flag: R7 vs commit X (r3_speed_ab, 12 rounds), on a quiet machine. Usage: bisect.sh X [X...]
cd /app/backend && set -a && . ./.env && set +a
R7=/var/lib/kkt_lab/wt_phase-release-7; W=/var/lib/kkt_lab/bis_wt; O=/root/r8/bisect; mkdir -p $O
[ -d $W ] || git -C /app worktree add -f --detach $W HEAD > /dev/null 2>&1
for X in "$@"; do
  [ -f $O/$X.log ] && grep -q "wizard" $O/$X.log && continue
  git -C $W checkout -q --detach $X && cp /app/backend/.env $W/backend/.env
  timeout 3000 python tools/lab/r3_speed_ab.py --r1 $R7/backend --cur $W/backend --rounds ${ROUNDS:-12} --out $O/$X.json > $O/$X.log 2>&1
  echo "$X $(grep -E 'wizard' $O/$X.log | cut -c1-140)" >> $O/summary.txt
done
