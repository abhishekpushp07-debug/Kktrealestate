#!/bin/bash
# R1222 C (lab): fresh preview copy -> snapshot bookings+ledger -> start cand1222 once -> compare (rebuild-volatile fields ignored).
T=/root/cand1222wt; O=/root/r1222/mig2; mkdir -p $O; B=/root/cnt1lab/bka3a_srv.sh; L=mongodb://127.0.0.1:27141; P=/root/.venv/bin/python
bash $B copy > $O/copy.log 2>&1
$P /root/r1222/ledger_cmp.py $L kkt_bka3a_lab save /var/lib/kkt_lab/r1222_ledger0.json > $O/save.txt
$P /root/r1222/dbhash.py $L kkt_bka3a_lab > $O/hash0.json
bash $B srv server 8092 $T > $O/srv.txt 2>&1; cp /var/lib/kkt_lab/bka3a_srv_8092.log $O/start.log; pkill -f "uvicorn.*port 8092"; sleep 3
$P /root/r1222/dbhash.py $L kkt_bka3a_lab > $O/hash1.json
$P /root/r1222/ledger_cmp.py $L kkt_bka3a_lab compare /var/lib/kkt_lab/r1222_ledger0.json > $O/compare.json 2>&1
bash $B down > /dev/null 2>&1; echo "DONE $(date -u +%T)" > $O/done.txt
