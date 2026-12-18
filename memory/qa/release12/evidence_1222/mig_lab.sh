#!/bin/bash
# R1222 C (lab): one-time steps at the 12.2.2 version bump on a fresh preview copy (private mongod, fake storage, Supabase off):
# hash every collection, start cand1222 twice, hash after each start, save the startup lines. Resumable by steps.txt.
T=/root/cand1222wt; O=/root/r1222/mig; mkdir -p $O; B=/root/cnt1lab/bka3a_srv.sh; L=mongodb://127.0.0.1:27141
step() { echo "$1 $(date -u +%T)" >> $O/steps.txt; }; done_() { grep -q "^$1 " $O/steps.txt 2>/dev/null; }
migs() { mongosh --port 27141 --quiet kkt_bka3a_lab --eval 'db.migrations.find({},{_id:0,step:1,version:1,took_s:1}).sort({step:1}).toArray()' > $1 2>&1; }
done_ copy || { bash $B copy > $O/copy.log 2>&1 && migs $O/mig0.txt && /root/.venv/bin/python /root/r1222/dbhash.py $L kkt_bka3a_lab > $O/hash0.json && step copy; }
for n in 1 2; do
  done_ start$n && continue
  bash $B srv server 8092 $T > $O/srv$n.txt 2>&1
  cp /var/lib/kkt_lab/bka3a_srv_8092.log $O/start$n.log; curl -s localhost:8092/api/health > $O/health$n.json
  pkill -f "uvicorn.*port 8092"; sleep 3
  migs $O/mig$n.txt; /root/.venv/bin/python /root/r1222/dbhash.py $L kkt_bka3a_lab > $O/hash$n.json; step start$n
done
bash $B down > /dev/null 2>&1; echo "DONE $(date -u +%T)" > $O/done.txt
