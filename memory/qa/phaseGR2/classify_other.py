#!/usr/bin/env python3
# GR2: classify the 'other' differences (main 95ea52b vs /root/old_wt2/oa2wt) and check that a6bdb26 had the old content.
import ast, json, subprocess
O, N = b"hindu-oa2-preview--14w2803g", b"owner-pulse--9wex5o8j"
other = json.load(open("/root/gr2/host_rewrite.json"))["oa2wt"]["other"]
def show(repo, rev, p):
    r = subprocess.run(["git", "-C", repo, "show", f"{rev}:{p}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None
out = {"format_only": [], "format_and_host": [], "content": []}
a6_same = 0
for p in other:
    new = show("/app", "95ea52b", p); old = open("/root/old_wt2/oa2wt/" + p, "rb").read()
    a6 = show("/root/gr2/oldb", "oldmain", p)
    a6_same += a6 == old
    cls = "content"
    if p.endswith(".py"):
        try:
            if ast.dump(ast.parse(new)) == ast.dump(ast.parse(old)):
                cls = "format_only"
            elif ast.dump(ast.parse(new)) == ast.dump(ast.parse(old.replace(O, N))):
                cls = "format_and_host"
        except SyntaxError:
            pass
    out[cls].append(p + ("" if a6 == old else "  [a6bdb26 != fork-2 folder]"))
json.dump(out, open("/root/gr2/other_classified.json", "w"), indent=1)
print({k: len(v) for k, v in out.items()}, "a6bdb26==old:", a6_same, "of", len(other))
for k in ("content",):
    print(k, *out[k], sep="\n  ")
