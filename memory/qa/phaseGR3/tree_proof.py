import subprocess, hashlib, json
G='/root/gr3/old.git'
def git(*a): return subprocess.run(['git','-C',G,*a],capture_output=True,check=True).stdout
def tree(rev):
    t={}
    for l in git('ls-tree','-r','-z',rev).split(b'\0'):
        if l:
            m,p=l.split(b'\t',1); mode,typ,sha=m.split(); t[p.decode()]=(mode.decode(),sha.decode())
    return t
def sha256(blob): return hashlib.sha256(git('cat-file','blob',blob)).hexdigest()
main_changed=set(open('/root/gr3/main_changed.txt').read().split('\n'))-{''}
stack=set(open('/root/gr3/stack_old.txt').read().split('\n'))-{''}
newmain=tree('refs/new/main')
pairs=[('phase-bk2','4e207ce'),('phase-oa1','58f68c0'),('phase-oa2','f624c50'),('phase-oa2-r1','4c88561')]
out={}
for tag,old in pairs:
    o=tree(old); n=tree(f'refs/newtags/{tag}^{{commit}}'); oldbase=tree('95ea52b')
    stack_here={p for p in set(o)|set(oldbase) if o.get(p)!=oldbase.get(p)}  # paths this old tag changed vs old R7
    differ=sorted(p for p in set(o)|set(n) if o.get(p)!=n.get(p))
    unexplained=[p for p in differ if p not in main_changed]
    not_main_content=[p for p in differ if p in main_changed and n.get(p)!=newmain.get(p)]
    s256_bad=[]; checked=0
    for p in sorted(stack_here - main_changed):
        a=o.get(p); b=n.get(p)
        if a is None and b is None: checked+=1; continue
        if a is None or b is None or a[0]!=b[0] or sha256(a[1])!=sha256(b[1]): s256_bad.append(p)
        checked+=1
    out[tag]={'old':old,'new':git('rev-parse','--short',f'refs/newtags/{tag}^{{commit}}').decode().strip(),
      'old_tree':git('rev-parse',f'{old}^{{tree}}').decode()[:12],'new_tree':git('rev-parse',f'refs/newtags/{tag}^{{tree}}').decode()[:12],
      'paths_differ':len(differ),'differ_in_main_changed':len(differ)-len(unexplained),'unexplained':unexplained,
      'differ_not_equal_cd3112c':not_main_content,'stack_paths_checked_sha256':checked,'stack_sha256_mismatch':s256_bad,
      'stack_paths_touched_by_main':sorted(stack_here & main_changed)}
    print(tag, {k:(len(v) if isinstance(v,list) else v) for k,v in out[tag].items()})
json.dump(out,open('/root/gr3/tree_proof.json','w'),indent=1)
