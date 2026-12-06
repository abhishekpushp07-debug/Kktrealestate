import json, sys
def pct(v,p):
    v=sorted(v); k=(len(v)-1)*p/100; f=int(k); c=min(f+1,len(v)-1); return round(v[f]+(v[c]-v[f])*(k-f))
for m in ('sa','rs'):
    d=json.load(open(f'/root/cm/f_{m}/freshness.json'))
    st=[json.loads(l) for l in open(f'/root/cm/f_{m}/server_trace.jsonl')]
    fs=[e for e in st if e['ev']=='flush_start']; fe=[e for e in st if e['ev']=='flush_end']
    deb=[]; dur=[]; acq=[]; tasks=[]
    for r in d:
        c=r['commit_wall']
        nxt=[e for e in fs if e['w']>c-0.3 and any(e['dirty'].get(k) for k in ('projects','blocks'))]
        if nxt:
            s=nxt[0]; deb.append(round((s['w']-c)*1000))
            end=[e for e in fe if e['w']>=s['w']]
            if end: dur.append(end[0]['ms'])
        near=[e for e in st if c-0.3<=e['w']<=c+0.1 and 'acq' in e]
        if near:
            acq.append(max(sum(e['acq'][1].values()) for e in near)); tasks.append(max(e['acq'][0] for e in near))
    sweeps=sorted({round(e['w']) for e in fs if e.get('wh','').startswith('job:read_model_sweep')})
    foreign=[e for e in fs if e.get('co')!='182de9cf' and any(e['dirty'].get(k) for k in ('projects','blocks','customers'))]
    print(m, f"commit→flush_start ms p50={pct(deb,50)} p95={pct(deb,95)} max={max(deb)} (n={len(deb)}); flush ms p50={pct(dur,50)} p95={pct(dur,95)} max={max(dur)}; after-commit tasks max={max(tasks)} queued max={max(acq)}; sweep flushes={len([e for e in fs if e.get('wh','').startswith('job:read_model_sweep')])}; foreign-ctx flushes holding scopes={len(foreign)}")
