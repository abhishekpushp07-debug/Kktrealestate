#!/bin/bash
# BW1 A/B: ONE fresh volume copy on 27131 (kkt_oabk_lab); A = phase-ob2r1 (/root/abA) on 8072, B = bw1 on 8073
cd /root && TREE=/root/bw1rwt bash /root/oabk/lab_up.sh volume > /dev/null; pkill -f "port 8071"; sleep 1
for x in "/root/abA 8072" "/root/bw1rwt 8073"; do set -- $x
  env DB_NAME=kkt_oabk_lab KKT_PREVIEW_DB=kkt_oabk_lab KKT_SRC_DB=kkt_oabk_lab KKT_JOB_SETTLE_S=86400 SEEDER_AS_OF_ENABLED=false DEMO_AUTO_REFRESH=false \
    bash /root/bk2_srv.sh $1 kkt_oabk_lab $2 mongodb://127.0.0.1:27131 > /dev/null
done
for port in 8072 8073; do for i in $(seq 200); do curl -s -m 5 localhost:$port/api/health | grep -q build && sleep 20 && break; sleep 3; done
  echo "up $port $(curl -s localhost:$port/api/health | grep -o '"build":"[^"]*"')"; done
