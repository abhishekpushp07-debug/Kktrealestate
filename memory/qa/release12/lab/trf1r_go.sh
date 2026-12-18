#!/bin/bash
# TRF1R lab (fresh copies only): trf1r_go.sh OUTDIR [nofin]
#  1. FIN + Universal on 3 servers from one fresh copy: W = 12.1.2 (/app), A = trf1r (its start-up step repairs), C = control
#  2. a NEW fresh copy: dry run → snapshot → trf1r server start (the step runs under the start-up lease) → snapshot →
#     diff, mismatch count, a second run (changes 0), the two ZZ bookings by name
O=$1; W=/root/trf1rwt; mkdir -p $O; B=$W/memory/qa/phaseBKALIFE/lab/bka3a_srv.sh
step() { echo "$1 $(date -u +%T)" >> $O/steps.txt; }
if [ "$2" != nofin ]; then
  bash $B copy > $O/up1.log 2>&1 || exit 1; step copy1
  W=$W bash $W/memory/qa/release12/lab/trf1_fin.sh $O/fin > $O/fin.log 2>&1; step fin
fi
pkill -f "uvicorn.*port 8092"; bash $B copy > $O/up2.log 2>&1 || exit 1; step copy2
cd $W/backend && set -a && . /app/backend/.env && set +a
export MONGO_URL=mongodb://127.0.0.1:27141 LAB_DB=kkt_bka3a_lab DB_NAME=kkt_bka3a_lab
PY=/root/.venv/bin/python
$PY tools/lab/trf1r_lab.py dry > $O/dry.json 2>$O/dry.err; step dry
$PY tools/lab/trf1r_lab.py snap $O/before.json > /dev/null; $PY -m tools.lab.trf1_mismatch_count > $O/mismatch_before.json 2>/dev/null
bash $B srv server 8092 $W > $O/srv.log 2>&1; step srv
cp /var/lib/kkt_lab/bka3a_srv_8092.log $O/server_start.log 2>/dev/null
$PY tools/lab/trf1r_lab.py snap $O/after.json > /dev/null
$PY tools/lab/trf1r_lab.py cmp $O/before.json $O/after.json > $O/cmp.json
$PY -m tools.lab.trf1_mismatch_count > $O/mismatch_after.json 2>/dev/null
$PY tools/lab/trf1r_lab.py run > $O/second.json 2>$O/second.err; step second
$PY - > $O/zz.json <<'EOF'
import json, os
from pymongo import MongoClient
db = MongoClient(os.environ["MONGO_URL"])[os.environ["LAB_DB"]]
out = {}
for n in ("BK-2627-3380", "BK-2627-3381"):
    b = db.bookings.find_one({"booking_number": n}, {"_id": 0, "id": 1, "flat_id": 1, "flat_snapshot": 1})
    f = db.flats.find_one({"booking_id": b["id"]}, {"_id": 0, "flat_number": 1})
    out[n] = {"shows": b["flat_snapshot"].get("flat_number"), "held_by_flat": (f or {}).get("flat_number")}
print(json.dumps(out))
EOF
grep -h 'trf1r' $O/server_start.log | tail -2 > $O/step_log.txt
pkill -f "uvicorn.*port 8092"; step DONE
