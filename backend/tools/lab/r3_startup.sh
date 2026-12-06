#!/bin/bash
# Release-3 startup check on a production-like copy (release-2 kkt_volume archive): dbHash per collection before/after
# booting this build (jobs parked), new indexes + build time, company code / staff fixtures on the copy. Usage: OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; BASE=${2:-phase-release-2}; WT=/tmp/wt_$BASE; mkdir -p $O; DST=kkt_r3_boot; PORT=8079
mongorestore --uri "$MONGO_URL" --gzip --archive=/root/kkt_db_backups/kkt_volume.archive.gz --quiet --nsFrom="kkt_volume.*" --nsTo="$DST.*" --drop
H='const h=db.runCommand({dbHash:1}).collections; const ix={}; db.getCollectionNames().forEach(c=>ix[c]=db[c].getIndexes().map(i=>i.name)); print(JSON.stringify({h, ix}))'
boot() { (cd $1 && DB_NAME=$DST SEEDER_AS_OF_ENABLED=false KKT_JOB_SETTLE_S=86400 python -m uvicorn server:app --host 127.0.0.1 --port $PORT > $2 2>&1 &)
  for i in $(seq 1 150); do grep -q "background tasks complete" $2 && break; sleep 2; done; sleep 5; pkill -f "port $PORT"; sleep 2; }
MIG='print(JSON.stringify(db.migrations.find({}, {_id:0}).toArray().map(m => m.name || m.id || m.key || JSON.stringify(m)).sort()))'
[ -d $WT ] || { git -C /app worktree prune; git -C /app worktree add -f $WT $BASE > /dev/null 2>&1; }; cp .env $WT/backend/.env
boot $WT/backend $O/boot_base.log  # live today: the base release has booted on this data
mongosh --quiet "$MONGO_URL/$DST" --eval "$H" > $O/before.json; mongosh --quiet "$MONGO_URL/$DST" --eval "$MIG" > $O/mig_before.json
boot /app/backend $O/boot.log
mongosh --quiet "$MONGO_URL/$DST" --eval "$MIG" > $O/mig_after.json
mongosh --quiet "$MONGO_URL/$DST" --eval "$H" > $O/after.json
mongosh --quiet "$MONGO_URL/$DST" --eval 'print(JSON.stringify({codes: db.companies.find({}, {_id:0, name:1, company_code:1}).toArray(), staff_requests: db.staff_requests.countDocuments({}), tscheck_users: db.users.countDocuments({email: /tscheck/i}), pin_users: db.users.countDocuments({pin_hash: {$exists: true}})}))' > $O/copy_facts.json
python3 - $O <<'EOF'
import json, re, sys
o = sys.argv[1]; b = json.load(open(f"{o}/before.json")); a = json.load(open(f"{o}/after.json"))
changed = sorted(c for c in set(b["h"]) | set(a["h"]) if b["h"].get(c) != a["h"].get(c))
newix = {c: sorted(set(a["ix"].get(c, [])) - set(b["ix"].get(c, []))) for c in a["ix"]}
lost = {c: sorted(set(b["ix"].get(c, [])) - set(a["ix"].get(c, []))) for c in b["ix"]}
log = open(f"{o}/boot.log").read()
t = re.findall(r"indexes ensured in ([0-9.]+)s", log) or re.findall(r"index budget exceeded", log)
print("collections changed by boot:", changed)
print("new indexes:", {c: v for c, v in newix.items() if v})
print("indexes removed:", {c: v for c, v in lost.items() if v})
print("index ensure at boot:", t)
print("migrations added by boot:", sorted(set(json.load(open(f"{o}/mig_after.json"))) - set(json.load(open(f"{o}/mig_before.json")))))
print("copy facts:", open(f"{o}/copy_facts.json").read().strip())
EOF
mongosh --quiet "$MONGO_URL/$DST" --eval 'db.dropDatabase()' > /dev/null
