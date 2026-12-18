#!/bin/bash
cd /app/backend && set -a && . ./.env && set +a
while pgrep -f "r3_speed_ab.py --r1 /app/backend" > /dev/null; do sleep 10; done
for i in 2; do [ -f /root/r8/bisect/swap$i.json ] || timeout 2000 python tools/lab/r3_speed_ab.py --r1 /app/backend --cur /var/lib/kkt_lab/wt_phase-release-7/backend --rounds 24 --out /root/r8/bisect/swap$i.json > /root/r8/bisect/swap$i.log 2>&1; done
echo SWAP DONE >> /root/r8/bisect/summary.txt
