import sys, json
rows=[l.rstrip('\n').split('\t') for l in open('/root/gr3/r7_vs_new.txt')]
cls={'a':[],'b':[],'c':[],'d':[]}
for st,p in rows:
    if p.startswith('memory/'): k='b'
    elif p.startswith(('test_reports/','e1_test_reports/')): k='c'
    elif p.startswith(('backend/tests/','backend/e1_tests/','tests/')) and p.endswith('.py'): k='a'
    else: k='d'
    cls[k].append(f"{st}\t{p}")
for k in 'abcd': print(k, len(cls[k]))
json.dump(cls, open('/root/gr3/classes.json','w'), indent=1)
with open('/root/gr3/classes.txt','w') as f:
    for k in 'abcd':
        f.write(f"## class {k}: {len(cls[k])}\n"); f.writelines(x+'\n' for x in cls[k])
