# compare a folder to a git tree (blob sha1 + mode) without running git in the folder
import os, sys, hashlib, subprocess, json, stat
gitdir, rev, root, out = sys.argv[1:5]
tree = {}
for line in subprocess.run(['git','-C',gitdir,'ls-tree','-r','-z',rev],capture_output=True,check=True).stdout.split(b'\0'):
    if not line: continue
    meta, path = line.split(b'\t',1); mode, typ, sha = meta.split()
    tree[path.decode()] = (mode.decode(), sha.decode())
seen = {}; extra = []
for dp, dns, fns in os.walk(root):
    rel = os.path.relpath(dp, root)
    if rel == '.' and '.git' in fns: fns.remove('.git')
    dns[:] = [d for d in dns if not (rel=='.' and d=='.git')]
    for n in fns + [d for d in dns if os.path.islink(os.path.join(dp,d))]:
        p = os.path.join(dp,n); r = os.path.normpath(os.path.join(rel,n))
        st = os.lstat(p)
        if stat.S_ISLNK(st.st_mode):
            data = os.readlink(p).encode(); mode='120000'
        else:
            data = open(p,'rb').read(); mode = '100755' if st.st_mode & 0o100 else '100644'
        sha = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
        seen[r] = (mode, sha)
    dns[:] = [d for d in dns if not os.path.islink(os.path.join(dp,d))]
diff = [p for p in tree if p in seen and seen[p] != tree[p]]
missing = [p for p in tree if p not in seen]
extra = [p for p in seen if p not in tree]
res = {'tree_paths':len(tree),'folder_paths':len(seen),'same':len(tree)-len(diff)-len(missing),'diff':diff,
       'missing_n':len(missing),'missing_outside_phase3r':[p for p in missing if not p.startswith('memory/qa/phase3r/')],'extra':sorted(extra)}
json.dump(res, open(out,'w'), indent=1)
print({k:(v if not isinstance(v,list) else len(v)) for k,v in res.items()})
print('diff', diff[:20]); print('missing outside phase3r', res['missing_outside_phase3r'][:20]); print('extra', sorted(extra)[:40])
