#!/bin/bash
# KA chain 3 (after chain2): full_sa rerun (first one voided: my side runs on port 8091 killed its shard 3), then the 2 missing ka Q-252 runs (chain1's loop skipped them, see steps.md), interleaved ka / oa2-r1 / ka.
while [ ! -f /root/ka/chain2.done ]; do sleep 30; done
cd /root/ka; [ -f full_sa/done.txt ] || ./shards.sh /root/kawt sa /root/ka/full_sa
git -C /root/kawt checkout -- memory/qa/phase2/connection_matrix.md 2>/dev/null
. /root/ka/lab.sh
mongo_up
for n in q252_kawt_2:kawt q252_oa2wt_4:oa2wt q252_kawt_3:kawt; do
  t=${n#*:}; n=${n%:*}; step $n && continue
  fresh kkt_ka_q252; srv /root/$t kkt_ka_q252 8062 1 > /dev/null; sleep 10
  (cd /root/kawt/backend && MONGO_URL=$LURL timeout 3000 $BASEPY /root/oa2r1/q252_only.py --base http://127.0.0.1:8062 --db kkt_ka_q252 --secs 60 \
    --out $O/$n.json > $O/$n.log 2>&1)
  pkill -f "port 8062"; sleep 3; cp $O/srv_8062.ver $O/srv_$n.ver
  mark $n "$(tail -1 $O/$n.log | cut -c1-80)"
done
mongo_down
echo "CHAIN3 DONE $(date -u +%T)" >> $O/steps.txt
