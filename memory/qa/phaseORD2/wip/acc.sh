#!/bin/bash
# ORD2 acceptance on fresh copies of preview: before (as stored) vs full rebuild with 12.2.8 code vs full rebuild with
# 12.2.9 code; and the receipt-allocation plans of every booking from both trees on the untouched copy. Lab only.
set -u
L=/var/lib/kkt_lab/ord2acc; P=27062; O=/root/ord2/acc; mkdir -p $L $O; cd /app/backend; set -a; . ./.env; set +a
T28=/app; T29=/var/lib/kkt_lab/ord2kwt; SRCDB=$DB_NAME
mongodump --uri="$MONGO_URL" --db=$SRCDB --gzip --archive=$L/p.archive.gz --quiet || exit 1
rm -rf $L/db; mkdir -p $L/db
mongod --port $P --dbpath $L/db --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 0.25 --fork --logpath $L/mongod.log >/dev/null || exit 1
run() { (cd $1/backend && MONGO_URL="mongodb://127.0.0.1:$P" DB_NAME=$2 timeout 1500 /root/.venv/bin/python /root/ord2/rebuild_diff.py $O/$3.json $4 > $O/$3.out 2>&1); echo "$3 $(tail -n 1 $O/$3.out | cut -c1-300)" >> $O/steps.txt; }
for db in acc28 acc29; do
  mongorestore --uri="mongodb://127.0.0.1:$P" --gzip --archive=$L/p.archive.gz --nsFrom="$SRCDB.*" --nsTo="$db.*" --drop --quiet
done
run $T28 acc28 before28 ""      # untouched copy, plans with 12.2.8 code
run $T29 acc29 before29 ""      # untouched copy, plans with 12.2.9 code
run $T28 acc28 rebuilt28 --rebuild
run $T29 acc29 rebuilt29 --rebuild
mongosh --port $P --quiet --eval 'db.adminCommand({shutdown:1})' >/dev/null 2>&1; sleep 2; rm -rf $L
/root/.venv/bin/python - <<'PY' >> $O/steps.txt
import json
S = {k: json.load(open(f"/root/ord2/acc/{k}.json")) for k in ("before28", "before29", "rebuilt28", "rebuilt29")}
def cmp(a, b):
    out = {}
    for c in S[a]:
        x, y = S[a][c], S[b][c]
        keys = set(x) | set(y)
        d = [k for k in keys if x.get(k) != y.get(k)]
        out[c] = f"{len(keys)} compared, {len(d)} differ" + (f" e.g. {sorted(d)[:3]}" if d else "")
    return out
for a, b in (("before28", "before29"), ("before28", "rebuilt28"), ("before29", "rebuilt29"), ("rebuilt28", "rebuilt29")):
    print(f"{a} vs {b}: {json.dumps(cmp(a, b))}")
print("ACC DONE")
PY
