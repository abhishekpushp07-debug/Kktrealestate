"""KA: overload summary (Q-265/266, JRN-694..696) from /root/ka/runs/ov_w*_run*.json + server logs."""

import glob
import json
import re

O = "/root/ka/runs"
rows, ok = [], True
for f in sorted(glob.glob(f"{O}/ov_w*_run*.json")):
    n = f.rsplit("/", 1)[1][:-5]
    d = json.load(open(f))
    o = d["overload"]
    st = {int(k): v for k, v in o["status"].items()}
    log = open(f"{O}/srv_{n}.log", errors="replace").read()
    ver = open(f"{O}/srv_{n}.ver").read().strip()
    noresp = log.count("No response returned")
    s5 = sum(v for k, v in st.items() if k >= 500)
    web_bad = {k: v for k, v in o["web_status"].items() if not re.search(r":2\d\d$", k)}
    web_n = sum(o["web_status"].values())
    bad_429 = st.get(429, 0) - o["slow_down_429"]
    good = d["PASS"] and st.get(0, 0) == 0 and s5 == 0 and bad_429 == 0 and not web_bad and noresp == 0 and set(st) <= {200, 429}
    ok &= good
    rows.append(f"{n:12} {ver.split(' workers ')[1]:>2}w  calls {o['calls']:4}  200 {st.get(200, 0):4}  429 {st.get(429, 0):3} (SLOW_DOWN+Retry-After "
                f"{o['slow_down_429']}, max {o.get('slow_down_ms_max')} ms)  dropped {st.get(0, 0)}  5xx {s5}  noresp_log {noresp}  "
                f"web {web_n} non-2xx {sum(web_bad.values())}  lab PASS {d['PASS']}  -> {'PASS' if good else 'FAIL'}  [{ver}]")  # fmt: skip
print("\n".join(rows))
print("Q-265/266 overall:", "PASS" if ok and len(rows) == 6 else "FAIL", f"({len(rows)} runs)")
