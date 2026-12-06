import json, sys
from datetime import datetime
for R in sys.argv[1:]:
    st=[json.loads(l) for l in open(f'{R}/server_trace.jsonl')]
    tl=[json.loads(l) for l in open(f'{R}/timeline.jsonl')]
    for e in tl: e['w']=datetime.fromisoformat(e['wall']).timestamp()
    fs=[e for e in st if e['ev']=='flush_start' and 'co' in e]
    bad=[e for e in fs if e['co']!='182de9cf' and any(e['dirty'].get(k) for k in ('projects','blocks','customers'))]
    out=[]
    for e in bad:
        cell=[x for x in tl if x['w']<=e['w'] and x.get('action')]
        ph=(cell[-1]['action'], cell[-1]['phase']) if cell else None
        out.append((e['co'], {k:len(v) for k,v in e['dirty'].items() if isinstance(v,list) and v}, ph))
    reds=[(x['action'],[r[0] for r in x['reds']]) for x in tl if x['ev']=='action_end' and x['reds']]
    print(R, 'sweep flushes in other companies holding KKT scopes:', out, '| red cells:', reds)
