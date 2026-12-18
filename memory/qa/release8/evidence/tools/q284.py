import json, glob, os
def pct(v,p):
    v=sorted(v); k=(len(v)-1)*p/100; f=int(k); c=min(f+1,len(v)-1); return round(v[f]+(v[c]-v[f])*(k-f),1)
S=('home_widgets','home_trends','status_counters.tower','status_counters.project')
res={}
for m in ('sa','rs'):
    for side in ('r7','main'):
        rows=[]; deb=[]; dur=[]
        for d in sorted(glob.glob(f'/root/r8/lab/fr_*_{m}_{side}')):
            if not os.path.exists(f'{d}/freshness.json'): continue
            rows+=json.load(open(f'{d}/freshness.json'))
            st=[json.loads(l) for l in open(f'{d}/server_trace.jsonl')]
            fs=[e for e in st if e['ev']=='flush_start']; fe=[e for e in st if e['ev']=='flush_end']
            for r in json.load(open(f'{d}/freshness.json')):
                c=r['commit_wall']; nx=[e for e in fs if e['w']>c-0.3 and any(e['dirty'].get(k) for k in ('projects','blocks'))]
                if nx:
                    deb.append((nx[0]['w']-c)*1000); end=[e for e in fe if e['w']>=nx[0]['w']]
                    if end: dur.append(end[0]['ms'])
        out={s:{'n':len([r for r in rows if s in r['ms']]),'p50':pct([r['ms'][s] for r in rows if s in r['ms']],50),'p95':pct([r['ms'][s] for r in rows if s in r['ms']],95),'max':max(r['ms'][s] for r in rows if s in r['ms'])} for s in S} if rows else {}
        out['missed']=sum(1 for r in rows if r['missed'])
        if deb: out['commit_to_flush']={'p50':pct(deb,50),'p95':pct(deb,95)}; out['flush_ms']={'p50':pct(dur,50),'p95':pct(dur,95),'max':max(dur)}
        res[(m,side)]=out
for m in ('sa','rs'):
    a,b=res.get((m,'r7')),res.get((m,'main'))
    if not a or not b: continue
    for s in S+('commit_to_flush','flush_ms'):
        if s in a and s in b:
            d=(b[s]['p95']-a[s]['p95'])/a[s]['p95']*100
            print(f"{m} {s:24s} r7 p50/p95 {a[s]['p50']}/{a[s]['p95']}  main p50/p95 {b[s]['p50']}/{b[s]['p95']}  Δp95 {d:+.1f}%")
    print(m,'missed r7',a['missed'],'main',b['missed'])
json.dump({f'{k[0]}_{k[1]}':v for k,v in res.items()}, open('/root/r8/lab/q284.json','w'), indent=1)
