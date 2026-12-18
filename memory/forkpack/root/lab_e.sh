cd /app/backend
for r in a b; do for x in 0 20; do
  timeout 1500 python3 tools/lab/load_lab.py --archive /root/kkt_db_backups/kkt_volume.archive.gz --src kkt_volume --workers 1 --steps 10,25 --secs 90 --fin $x --label "A1-e3 fin=$x pair $r" --out /app/memory/qa/phaseA1/lab/q128_g${r}_fin$x.md > /root/lab_g${r}_fin$x.log 2>&1
done; done
echo DONE > /root/lab_g.done
