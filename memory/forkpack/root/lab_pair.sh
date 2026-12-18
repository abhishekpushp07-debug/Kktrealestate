cd /app/backend
for x in 0 20; do
  timeout 1500 python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume --workers 1 --steps 10,25 --secs 90 --fin $x --label "fin=$x r2" --out /app/memory/qa/phaseA1/lab/q128_r2_fin$x.md > /root/lab_r2_fin$x.log 2>&1
done
