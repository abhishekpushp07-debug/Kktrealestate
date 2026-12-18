"""S9 live probe (REQ-691, JRN-374): anonymous, read-only. Every 10 min: GET https://billpe.com/api/health and the static
bundle (index.html → main JS/CSS). Records DNS/TCP/TLS/TTFB/total, server time and cold starts (first hit > 5 s).
Nothing else is ever sent to the live site: no login, no API besides /api/health, no cookies.
  python tools/lab/live_probe.py --hours 24 --every 600 --out /app/memory/qa/phase5s/lab/live_probe.jsonl"""

import argparse
import json
import re
import subprocess
import time
from datetime import UTC, datetime

SITE = "https://billpe.com"
FMT = '{"code":%{http_code},"dns":%{time_namelookup},"tcp":%{time_connect},"tls":%{time_appconnect},' \
      '"ttfb":%{time_starttransfer},"total":%{time_total},"bytes":%{size_download}}'  # fmt: skip


def curl(url, headers=False):
    cmd = ["curl", "-s", "-o", "/tmp/live_probe_body", "-w", FMT, "--max-time", "60", "-H", "Cache-Control: no-cache",
           "--compressed", url]  # fmt: skip
    if headers:
        cmd[1:1] = ["-D", "/tmp/live_probe_headers"]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    try:
        return json.loads(out)
    except ValueError:
        return {"code": 0, "error": out[:200]}


def once():
    row = {"at": datetime.now(UTC).isoformat()}
    h = curl(f"{SITE}/api/health", headers=True)
    try:
        hdr = open("/tmp/live_probe_headers").read()
        m = re.search(r"server-timing:[^\n]*total;dur=([\d.]+)", hdr, re.I)
        h["server_ms"] = float(m.group(1)) if m else None
        h["cf"] = (re.search(r"cf-cache-status:\s*(\S+)", hdr, re.I) or [None, None])[1]
        body = json.load(open("/tmp/live_probe_body"))
        st = body.get("startup") or {}
        h["uptime_s"], h["startup_phase"] = body.get("uptime_s"), st.get("phase")
    except (OSError, ValueError):
        pass
    h["cold"] = h.get("total", 0) > 5
    row["health"] = h
    row["health_again"] = curl(f"{SITE}/api/health")
    idx = curl(f"{SITE}/")
    row["index"] = idx
    html = open("/tmp/live_probe_body", errors="ignore").read() if idx.get("code") == 200 else ""
    for kind, pat in (("main_js", r'src="(/static/js/main[^"]+)"'), ("main_css", r'href="(/static/css/main[^"]+)"')):
        m = re.search(pat, html)
        if m:
            row[kind] = curl(SITE + m.group(1)) | {"file": m.group(1)}
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--every", type=int, default=600)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    end = time.time() + a.hours * 3600
    while time.time() < end:
        r = once()
        with open(a.out, "a") as fh:
            fh.write(json.dumps(r) + "\n")
        time.sleep(a.every)
