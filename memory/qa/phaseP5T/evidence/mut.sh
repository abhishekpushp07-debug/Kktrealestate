#!/bin/bash
# P5T mutation demos (local, reverted): M1 a P5 header in the Excel, M2 a P5 deal figure in a visible column
cd /root/p5t; T=/root/p5twt/backend
mut() {  # mut NAME FILE PY_OLD PY_NEW
  local n=$1 f=$2; [ -f $n/done ] && return
  python3 - "$T/$f" "$3" "$4" <<'EOF'
import sys
p, old, new = sys.argv[1:]; s = open(p).read(); assert old in s, "mutation anchor missing"; open(p, "w").write(s.replace(old, new, 1))
EOF
  RUN=$n TREE=/root/p5twt FILES="tests/test_a3_inv.py" ./runf.sh sa > $n.out 2>&1
  git -C /root/p5twt checkout -- backend/$f; git -C /root/p5twt status --short > $n/git_status_after.txt; touch $n/done
}
mut m1_header reports_powerful/export.py '    ws.append(head)' '    ws.append(["P5 " + str(head[0]), *head[1:]])'
mut m2_figure reports_powerful/inv.py '            k: _no_deal(v)
            for k, v in x.items()' '            k: (x["agreement_value"] if k == "area" and x.get("agreement_value") else _no_deal(v))
            for k, v in x.items()'
echo "MUT DONE $(date -u +%T)" >> steps.txt
