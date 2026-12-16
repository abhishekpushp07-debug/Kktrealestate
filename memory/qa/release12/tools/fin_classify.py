"""R12a Q-1561: classify FIN golden differences (314ddcb vs r12a). Every number (as a multiset per response) must match;
every changed text must be DL1's on-purpose 'Total deal (incl. charges)' wording."""
import collections, gzip, json, re
b = json.load(gzip.open('/root/kkt_golden/fin_base.json.gz', 'rt')); n = json.load(gzip.open('/root/kkt_golden/fin_new.json.gz', 'rt'))
num = re.compile(r'[-−]?[₹]?\d[\d,]*(?:\.\d+)?\s?(?:Cr|L|%)?')
DL1 = ('total deal', 'charges', 'penalt', 'universal book', 'incl.', 'agreement value plus every other charge')
def flat(x, out):
    if isinstance(x, dict): [flat(v, out) for v in x.values()]
    elif isinstance(x, list): [flat(v, out) for v in x]
    elif isinstance(x, bool) or x is None: pass
    elif isinstance(x, (int, float)): out.append(('n', repr(x)))
    elif isinstance(x, str): out.append(('s', x))
    return out
R = {'responses': len(b), 'differing': 0, 'number_differences': [], 'other_text': [], 'missing': [k for k in b if k not in n]}
for k in b:
    if k not in n or b[k] == n[k]: continue
    R['differing'] += 1
    sb, sn = flat(b[k], []), flat(n[k], [])
    tok = lambda ss: collections.Counter(t for s in ss for t in ([s[1]] if s[0] == 'n' else num.findall(s[1])))
    if tok(sb) != tok(sn): R['number_differences'].append(k)
    tb = collections.Counter(s[1] for s in sb if s[0] == 's'); tn = collections.Counter(s[1] for s in sn if s[0] == 's')
    R['other_text'] += [[k, t] for t in list((tb - tn).elements()) + list((tn - tb).elements()) if not any(w in t.lower() for w in DL1)]
R['PASS'] = not (R['number_differences'] or R['other_text'] or R['missing'])
json.dump(R, open('/root/r12a/gate/fin_classify.json', 'w'), indent=1); print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in R.items()}))
