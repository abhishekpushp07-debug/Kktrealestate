import sys

sys.path.insert(0, "/root/ka/tools/bw1r")
sys.path.insert(0, "/root/bw1rwt/backend/tools/lab")
from oa2_common import Lab
from oabk_lab import text
from oabk_web_ab import export

A, B = Lab("http://localhost:8072", "kkt_oabk_lab"), Lab("http://localhost:8073", "kkt_oabk_lab")
for L in (A, B):
    L.people(("owner",))
seen = []
for L in (A, B):
    export(L, "owner", "prj", "PRJ-1", "pdf")
for name, L in (("A", A), ("B", B), ("A", A)):
    st, _, d = export(L, "owner", "prj", "PRJ-1", "xlsx")
    t = text(d, "xlsx") if st == 200 else []
    data = "\n".join(t).split("Data", 1)[-1].split("\n")[2:5]
    seen.append((name, st, [x[:8] for x in data]))
for s in seen:
    print(s)
