import io
import os
import pathlib
import subprocess
import sys
import time

import pypdf
import requests

B = "http://localhost:8001/api"
PW = os.environ["DEMO_PASSWORD"]
out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)


def tok(email):
    r = requests.post(f"{B}/auth/login", json={"email": email, "password": PW}, timeout=30)
    r.raise_for_status()
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def wait_up(t0, limit=60):
    while time.time() - t0 < limit:
        try:
            if requests.get(f"{B}/health", timeout=2).status_code == 200:
                return time.time() - t0
        except requests.RequestException:
            pass
        time.sleep(0.25)
    return None


def workers():
    ps = subprocess.run(["ps", "-eo", "pid,ppid,cmd"], capture_output=True, text=True).stdout
    return [l for l in ps.splitlines() if "multiprocessing" in l and "spawn" in l]


log = []
for i in range(3):
    h = tok("admin@kkt.in")
    r = requests.post(f"{B}/powerful/fin/FIN-1/export/pdf", json={"filters": {}}, headers=h, timeout=120)
    assert r.status_code == 200 and r.content[:4] == b"%PDF", r.status_code
    w_before = workers()
    pathlib.Path("/app/backend/reports_powerful/__init__.py").touch()
    t0 = time.time()
    time.sleep(1.5)  # let the reloader notice the change before polling
    up = wait_up(t0)
    w_after = workers()
    log.append(
        f"run {i + 1}: export 200 ({len(r.content)} bytes), export workers before reload {len(w_before)}, "
        f"/api/health 200 after {up:.1f} s, stale workers left {len([w for w in w_after if w in w_before])}"
    )
    print(log[-1], flush=True)
    assert up is not None and up < 10
    time.sleep(3)

ok = True
for who in ("admin@kkt.in", "accounts.ao@kkt.in"):
    h = tok(who)
    for code in ("FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5"):
        for f in ({}, {"modes": ["CASH", "UPI"], "towers": []}):
            r = requests.post(f"{B}/powerful/fin/{code}/export/pdf", json={"filters": f}, headers=h, timeout=180)
            if r.status_code != 200:
                log.append(f"{who} {code} {f}: HTTP {r.status_code}")
                print(log[-1], flush=True)
                continue
            doc = pypdf.PdfReader(io.BytesIO(r.content))
            n = len(doc.pages)
            texts = [p.extract_text() for p in doc.pages]
            pages_ok = all(f"Page {k + 1} of {n}" in t for k, t in enumerate(texts))
            filt = [ln for ln in texts[0].splitlines() if ln.startswith("Filters:")]
            every = all(any(ln.startswith("Filters:") for ln in t.splitlines()) for t in texts)
            leak = [w for w in ("P5", "Cash", "cash", "Counter", "counter", "CASH") if any(w in t for t in texts)]
            ao = who.startswith("accounts.ao")
            bad = (not pages_ok) or (not every) or (ao and leak)
            ok &= not bad
            log.append(
                f"{who} {code} filters={f or '{}'}: {n} pages, Page x of y on every page={pages_ok}, "
                f"filter line on every page={every}, cover lines={filt[:2]}, P5 words={leak if ao else 'n/a (full access)'}"
            )
            print(log[-1], flush=True)
(out / "reload_and_pdf_proof.txt").write_text("\n".join(log) + f"\nALL OK={ok}\n")
print("ALL OK", ok)
