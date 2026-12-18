#!/usr/bin/env python3
# GR2 REQ-1199: tracked files on main 95ea52b vs the fork-#2 folders (/root/old_wt2/*); classify host-rewrite-only differences.
import os, subprocess, json, collections
OLD_SLUG, NEW_SLUG = b"hindu-oa2-preview--14w2803g", b"owner-pulse--9wex5o8j"
stack = {l.strip() for l in open("/app/memory/forkpack/stack_files.txt") if l.strip()}
ls = subprocess.run(["git", "-C", "/app", "ls-tree", "-r", "-z", "95ea52b"], capture_output=True).stdout.split(b"\0")
entries = [(e.split(b"\t", 1)[1].decode(), e.split()[2].decode(), e.split()[0].decode()) for e in ls if e]
p = subprocess.Popen(["git", "-C", "/app", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def blob(sha):
    p.stdin.write(sha.encode() + b"\n"); p.stdin.flush()
    hdr = p.stdout.readline().split()
    data = p.stdout.read(int(hdr[2])); p.stdout.read(1)
    return data


res = {}
for tree in ("oa2wt", "oa1wt", "bk2wt"):
    root = f"/root/old_wt2/{tree}"
    c = collections.defaultdict(list)
    for path, sha, mode in entries:
        if tree == "oa2wt" and path in stack:
            continue
        f = os.path.join(root, path)
        if mode == "120000":
            new = blob(sha)
            cls = "same" if os.path.islink(f) and os.readlink(f).encode() == new else "other"
            c[cls].append(path); continue
        if not os.path.isfile(f):
            c["absent_in_old"].append(path); continue
        new, old = blob(sha), open(f, "rb").read()
        if new == old:
            c["same"].append(path)
        elif old.replace(OLD_SLUG, NEW_SLUG) == new:
            c["host_rewrite_only"].append(path)
        else:
            c["other"].append(path)
    res[tree] = {k: sorted(v) for k, v in c.items()}
    print(tree, {k: len(v) for k, v in c.items()})
json.dump(res, open("/root/gr2/host_rewrite.json", "w"), indent=1)
o = res["oa2wt"]
with open("/root/gr2/host_rewrite_files.txt", "w") as fh:
    for path in o.get("host_rewrite_only", []):
        fh.write(path + "\n")
with open("/root/gr2/other_diff_files.txt", "w") as fh:
    for path in o.get("other", []):
        fh.write(path + "\n")
code = [x for x in o.get("host_rewrite_only", []) if not x.startswith("memory/")]
print("oa2wt host-rewrite-only outside memory/:", len(code))
print("\n".join(code))
print("oa2wt other differences:", o.get("other", []))
