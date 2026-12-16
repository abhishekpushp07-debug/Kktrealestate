import json, sys
from datetime import datetime
R=sys.argv[1]; act=sys.argv[2] if len(sys.argv)>2 else 'stage complete'
tl=[json.loads(l) for l in open(f'{R}/timeline.jsonl')]
for e in tl: e['w']=datetime.fromisoformat(e['wall']).timestamp()
st=[json.loads(l) for l in open(f'{R}/server_trace.jsonl')]
# window: from setup booking POST of the action to its first after read
a=[e for e in tl if (e.get('action') or '').startswith(act)]
w0=a[0]['w']-0.5; w1=a[-1]['w']
ev=[('C',e['w'],e) for e in a]+[('S',e['w'],e) for e in st if w0<=e['w']<=w1]
ev.sort(key=lambda x:x[1])
for k,w,e in ev:
    x={kk:v for kk,v in e.items() if kk not in ('wall','w','t','etag','age','xc','db_newest','action','home','status')}
    if k=='C' and e['ev']=='http' and e['p']=='/dashboard/widgets': continue
    print(f"{w-w0:7.3f} {k} {json.dumps(x)[:230]}")
