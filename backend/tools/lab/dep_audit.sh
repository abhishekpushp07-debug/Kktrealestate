#!/bin/bash
# Dependency audit for a release (DEP, 12.2.5): BOTH views, both kept.
#   1. requirements.txt (pip-audit -r): what we pin. It skips URL-pinned wheels (litellm, emergentintegrations) and
#      venv tooling (pip, setuptools), and it can fail to resolve the Emergent wheel index (then its .err says so).
#   2. the INSTALLED venv (pip-audit --path site-packages): what actually runs, URL wheels and tooling included.
#   3. the website (yarn audit, dependencies + devDependencies).
# usage: tools/lab/dep_audit.sh TREE VENV OUTDIR PIP_AUDIT   (PIP_AUDIT: a pip-audit binary from its own venv)
T=$1; V=$2; O=$3; PA=${4:-pip-audit}; mkdir -p $O
SP=$(ls -d $V/lib/python3*/site-packages | head -1)
$PA -r $T/backend/requirements.txt --format json > $O/pip_audit_requirements.json 2> $O/pip_audit_requirements.err
echo "requirements.txt view: exit $?" > $O/summary.txt
$PA --path $SP --format json > $O/pip_audit_venv.json 2> $O/pip_audit_venv.err
echo "installed venv view ($SP): exit $?" >> $O/summary.txt
(cd $T/frontend && yarn audit --json --groups dependencies devDependencies > $O/yarn_audit.jsonl 2> $O/yarn_audit.err)
echo "yarn audit: exit $? (non-zero = advisories found)" >> $O/summary.txt
python3 - "$O" >> $O/summary.txt <<'PY'
import collections, json, sys
O = sys.argv[1]
for name in ("pip_audit_requirements.json", "pip_audit_venv.json"):
    try:
        d = json.load(open(f"{O}/{name}"))
    except Exception:
        print(name, "no result (see its .err)")
        continue
    c = collections.Counter()
    for x in d["dependencies"] if isinstance(d, dict) else d:
        c.update({f"{x['name']} {x.get('version')}": len({v["id"] for v in x.get("vulns", [])})} if x.get("vulns") else {})
    print(name, sum(c.values()), "unique per package:", dict(sorted(c.items())))
adv = {}
for line in open(f"{O}/yarn_audit.jsonl"):
    o = json.loads(line)
    if o["type"] == "auditAdvisory":
        a = o["data"]["advisory"]
        adv[a["id"]] = (a["module_name"], a["severity"])
print("yarn_audit", len(adv), "unique:", sorted(set(adv.values())))
PY
cat $O/summary.txt
