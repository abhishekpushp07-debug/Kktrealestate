#!/bin/bash
# SPD1 orchestrator condition 2 + 3, ALONE, resumable (/root/spd1/boot/steps.txt).
# 2: fresh preview copy (RS, transactions): 12.2.2 → 12.2.3 → 12.2.3 again (no step) → 12.2.2; health, the 12 key pages, FIN after each.
# 3: 20 sign-ins at once on 12.2.3 with BCRYPT_THREADS=1: p50/p95/max, errors, timeouts.
O=/root/spd1/boot; mkdir -p $O; . /root/r12bk/lib.sh; L=$KKT_LAB_TMP/r12bk_logs; mkdir -p $L
TC=/root/cand1223; D=kkt_fingold_spd1_boot
step snap || { mup; snap $KKT_LAB_TMP/spd1_boot.archive && mark snap; }
step rest || { mup; rest $KKT_LAB_TMP/spd1_boot.archive $D && mark rest; }
fin() { (cd $T22/backend && MONGO_URL=$M timeout 2400 $PY tools/fin_golden.py --base http://127.0.0.1:$PORT --db $D --out $O/$1_fin.json.gz > $O/$1_fin.log 2>&1); }
for s in "b22 $T22" "b23 $TC" "b23b $TC" "b22r $T22"; do set -- $s
  step $1 || { mup; srv $2 $D $L/spd1_$1.log; facts $1 $D $L/spd1_$1.log
    MONGO_URL=$M $PY /root/r12bk/pages.py http://127.0.0.1:$PORT $D $O/$1_pages.json > $O/$1_pages.txt 2>&1
    fin $1; stop; mark $1 "$(tail -1 $O/facts.txt) | pages $(tail -1 $O/$1_pages.txt | cut -c1-80) | $(tail -1 $O/$1_fin.log | cut -c1-60)"; }
done
cd $T22/backend && for p in "b22 b23" "b22 b23b" "b22 b22r"; do set -- $p
  grep -q "^$1 vs $2 FIN" $O/steps.txt || echo "$1 vs $2 FIN: $($PY tools/fin_golden.py --diff $O/$1_fin.json.gz $O/$2_fin.json.gz 2>&1 | tail -1)" >> $O/steps.txt
done
step burst || { mup; BCRYPT_THREADS=1 srv $TC $D $L/spd1_burst.log
  $PY - > $O/burst.txt 2>&1 <<'EOF'
import asyncio, os, time, httpx
B = "http://127.0.0.1:8065"; H = {"X-Rate-Limit-Bypass": os.environ["LOGIN_RATE_LIMIT_BYPASS_TOKEN"]}
async def one(c):
    t = time.perf_counter()
    try:
        r = await c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}, headers=H)
        return (time.perf_counter() - t), r.status_code
    except Exception as e:
        return (time.perf_counter() - t), type(e).__name__
async def main():
    async with httpx.AsyncClient(base_url=B, timeout=120) as c:
        await one(c)
        for rnd in range(3):
            res = await asyncio.gather(*(one(c) for _ in range(20)))
            ts = sorted(x[0] for x in res); st = [x[1] for x in res]
            h = await c.get("/api/health")
            print(f"round {rnd + 1}: 20 sign-ins p50 {ts[9]:.2f}s p95 {ts[18]:.2f}s max {ts[-1]:.2f}s statuses {sorted(set(map(str, st)))} "
                  f"non-200 {sum(1 for s in st if s != 200)} | health {h.status_code}")
asyncio.run(main())
EOF
  stop; mark burst "$(tr '\n' ' ' < $O/burst.txt | cut -c1-400)"; }
mup; drop $D; mdown; echo "BOOT DONE $(date -u +%T)" >> $O/steps.txt
