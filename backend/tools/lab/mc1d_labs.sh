#!/bin/bash
# MC1d labs (sequential, nohup-safe): 2-company counter race ×3, identity + rollback drill on the release-4 copy and the
# volume copy, second-company isolation smoke. Usage: tools/lab/mc1d_labs.sh OUTDIR
cd /app/backend; set -a && . ./.env && set +a
O=$1; mkdir -p $O
drain() { local i; for i in $(seq 1 90); do [ "$(ss -tan state time-wait | wc -l)" -lt 200 ] && return; sleep 2; done; }
for i in 1 2 3; do
  drain; timeout 600 python tools/lab/mc1_counter_race.py --procs 8 --tasks 50 --series-n 20 --out $O/counter_race_$i.json > $O/counter_race_$i.log 2>&1
done
drain; timeout 1800 python tools/lab/mc1d_identity.py --src kkt_mc1d_r4src --dst kkt_mc1d_r4 --out $O/identity_r4.json > $O/identity_r4.log 2>&1
drain; timeout 2400 python tools/lab/mc1d_identity.py --src /root/kkt_db_backups/kkt_volume.archive.gz:kkt_volume --dst kkt_mc1d_vol --out $O/identity_vol.json > $O/identity_vol.log 2>&1
drain; timeout 2400 python tools/lab/mc1_isolation_smoke.py --src kkt_mc1d_r4src --out $O/isolation.json > $O/isolation.log 2>&1
drain; timeout 1200 python tools/lab/mc1d_sweep_lab.py --src kkt_mc1d_r4src --out $O/sweep_lab.json > $O/sweep_lab.log 2>&1
echo MC1D LABS DONE >> $O/labs.done
