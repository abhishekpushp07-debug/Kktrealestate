cd /app/backend
O=/app/memory/qa/phaseA1/q128_pooled; mkdir -p $O
for i in 1 2 3; do for x in 0 20; do
  [ -f $O/ab_fin${x}_$i.json ] && continue
  timeout 2400 python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume --workers 1 --steps 10,25 --secs 300 --fin $x --label "Q-128 pooled fin=$x run $i" --out $O/ab_fin${x}_$i.md > /root/q128_fin${x}_$i.log 2>&1
done
python3 tools/lab/ab_pool.py $O fin0,fin20 > $O/pooled.md
python3 - <<'P' && break
import json,glob,sys
n={}
for f in glob.glob("/app/memory/qa/phaseA1/q128_pooled/ab_*.json"):
    arm=f.split("ab_")[1].split("_")[0]
    for s in json.load(open(f)):
        for k,v in (s.get("screens_raw") or {}).items():
            if k in ("home","booking","bookings","customer","customers","dues"): n[(arm,s["users"],k)]=n.get((arm,s["users"],k),0)+len(v)
sys.exit(0 if n and min(n.values())>=150 else 1)
P
done
echo DONE > /root/q128.done
