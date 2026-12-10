"""OB: off-box dev backup of the git bundle + forkpack + handoff notes to Supabase (REQ-1354…1360).

python -m tools.offbox_backup scan|upload|list|restore-check   (run from backend/, preview env only)
"""

from __future__ import annotations

import argparse
import asyncio
import glob
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BUCKET = "kkt-devbackup"
BUNDLE = "/root/gr/kkt_branches.bundle"
KEEP, MAX_SHARE = (
    1,
    0.10,
)  # one stamp: preview and prod share one Supabase project (supa.env_name), company backups first
MIMES = ["application/octet-stream"]
PATTERNS = {
    "jwt": re.compile(rb"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "supabase-secret": re.compile(rb"sb_secret_[A-Za-z0-9_-]{16,}"),
    "stripe-live": re.compile(rb"[sr]k_live_[A-Za-z0-9]{16,}"),
    "private-key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "aws-key": re.compile(rb"AKIA[0-9A-Z]{16}"),
}
KNOWN = {  # root-accepted (OB): expired 15-min preview access tokens read by e1_tests/_mc2.py and _mc4.py, not keys
    "jwt: backend/e1_tests/tscheck_mc2_company.json",
    "jwt: backend/e1_tests/tscheck_mc4_company.tok",
    "jwt: backend/tests/test_offbox_backup.py",  # phase-ob 80f0a9c…cabd1b9: a fake {"sub":"xxxxxxx"} fixture, unsigned
}
SECRET_NAME = re.compile(r"(KEY|SECRET|TOKEN|PASSWORD)", re.IGNORECASE)


def sources() -> list[str]:
    files = [BUNDLE, *sorted(glob.glob("/app/memory/forkpack/*"))]
    files += sorted(glob.glob("/root/HANDOFF_*.md")) + sorted(glob.glob("/root/*/steps.md"))
    return [f for f in files if os.path.isfile(f) and allowed(f)]


def allowed(path: str) -> bool:
    name = os.path.basename(path).lower()
    bad = name.startswith(".env") or name.endswith(".env") or name == "test_credentials.md"
    return not (bad or "/var/lib/kkt_lab" in path or re.search(r"\.(archive|bson|dump)(\.gz)?$", name))


def live_values() -> list[bytes]:
    return [v.encode() for k, v in os.environ.items() if SECRET_NAME.search(k) and len(v) >= 16]


def scan_bytes(data: bytes, values: list[bytes]) -> list[str]:
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    hits = [n for n, p in PATTERNS.items() if p.search(data)]
    return hits + ["live-secret-value" for v in values if v in data][:1]


def git(*a: str, cwd: str | None = None) -> str:
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def scan_bundle(bundle: str) -> list[str]:
    """Every path and every blob in the bundle's full history; findings name the path + pattern, never the value."""
    values, out = live_values(), []
    with tempfile.TemporaryDirectory(prefix="ob_scan_") as d:
        git("clone", "-q", "--mirror", bundle, d)
        for p in set(git("log", "--all", "--name-only", "--format=", cwd=d).split()):
            if not allowed(p):
                out.append(f"path-ever-committed: {p}")
        where = blob_paths(d)
        cat = subprocess.Popen(["git", "cat-file", "--batch-all-objects", "--batch"], cwd=d, stdout=subprocess.PIPE)
        while head := cat.stdout.readline().split():
            data = cat.stdout.read(int(head[2]) + 1)[:-1]
            if head[1] == b"blob":
                sha = head[0].decode()
                out += [f"{h}: {where.get(sha, sha)}" for h in scan_bytes(data, values)]
        cat.wait()
    return sorted(set(out))


def blob_paths(repo: str) -> dict[str, str]:
    lines = git("rev-list", "--all", "--objects", cwd=repo).splitlines()
    return {ln.split(" ", 1)[0]: ln.split(" ", 1)[1] for ln in lines if " " in ln}


def scan_all() -> list[str]:
    values, out = live_values(), []
    for f in sources():
        if f == BUNDLE:
            out += scan_bundle(f)
        else:
            out += [f"{h}: {f}" for h in scan_bytes(Path(f).read_bytes(), values)]
    return out


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parts(size: int, limit: int) -> list[tuple[int, int]]:
    step = max(1, limit - (1 << 20))
    return [(o, min(step, size - o)) for o in range(0, size, step)] or [(0, 0)]


def fits(upload_bytes: int, plan_bytes: int) -> bool:
    """Kept stamps + the new one (both exist until the prune) stay within 10 % of the plan."""
    return (KEEP + 1) * upload_bytes <= MAX_SHARE * plan_bytes


def prefix() -> str:
    import supa

    if supa.env_name() != "preview":
        sys.exit("STOP: offbox_backup runs with the preview env only")
    if not supa.host_ok():  # the app's host proof needs its DB; this operator tool runs in the preview pod, no DB
        supa._verified("offbox_backup operator tool, preview pod")
    return f"{supa.env_name()}/devbackup/"


def preview_project() -> bool:
    """Independent of the app's host proof: SUPABASE_URL's project ref must be the preview project's (values never printed)."""
    from urllib.parse import urlparse

    host = urlparse((os.environ.get("SUPABASE_URL") or "").strip()).hostname or ""
    ref, want = host.split(".")[0], (os.environ.get("SUPABASE_PREVIEW_PROJECT_REF") or "").strip()
    return bool(ref and want) and host.endswith(".supabase.co") and ref == want


def ls(p: str) -> list[dict]:
    import supa

    return asyncio.run(supa.list_prefix(BUCKET, p))


def ensure_bucket() -> None:
    import supa

    have = {b["id"] for b in supa.req_sync("GET", "/bucket").json()}
    if BUCKET not in have:
        body = {"public": False, "file_size_limit": supa.file_limit(), "allowed_mime_types": MIMES}
        supa.req_sync("POST", "/bucket", json={"id": BUCKET, "name": BUCKET, **body})


def stamps() -> list[str]:
    return sorted(o["name"] for o in ls(prefix()))


def upload() -> dict:
    import supa

    found = set(scan_all())
    if found - KNOWN:
        sys.exit("STOP: secret scan found\n" + "\n".join(sorted(found - KNOWN)))
    if not fits(sum(os.path.getsize(f) for f in sources()), supa.plan_bytes()):
        sys.exit("offbox: the dev backup would exceed 10 % of the Supabase plan; not uploaded")
    ensure_bucket()
    stamp, limit, files = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()), supa.file_limit(), []
    root = prefix() + stamp
    for f in sources():
        size, name, keys = os.path.getsize(f), f.lstrip("/").replace("/", "__"), []
        with open(f, "rb") as fh:
            for i, (off, n) in enumerate(parts(size, limit)):
                fh.seek(off)
                keys.append(f"{root}/{name}.part{i:03d}")
                supa.put_sync(BUCKET, keys[-1], fh.read(n), MIMES[0])
        files.append({"src": f, "bytes": size, "sha256": sha256(f), "parts": keys})
    heads = git("bundle", "list-heads", BUNDLE)
    manifest = {"stamp": stamp, "files": files, "heads": heads, "known_findings": sorted(found & KNOWN)}
    supa.put_sync(BUCKET, f"{root}/manifest.json", json.dumps(manifest, indent=1).encode(), MIMES[0])
    total = sum(x["bytes"] for x in files)
    for old in stamps()[:-KEEP]:
        asyncio.run(supa.delete(BUCKET, [f"{prefix()}{old}/{o['name']}" for o in ls(f"{prefix()}{old}/")]))
    return {"stamp": stamp, "files": len(files), "bytes": total, "kept": stamps()}


def restore_check() -> dict:
    """Rebuild every ref from Supabase alone into an empty /tmp folder; same commit ids as the manifest."""
    import supa

    stamp = stamps()[-1]
    with tempfile.TemporaryDirectory(prefix="ob_restore_") as d:
        m = json.loads(supa.get_sync(BUCKET, f"{prefix()}{stamp}/manifest.json")[0])
        bad = []
        for f in m["files"]:
            out = os.path.join(d, os.path.basename(f["src"]))
            with open(out, "wb") as fh:
                fh.writelines(supa.get_sync(BUCKET, k)[0] for k in f["parts"])
            if sha256(out) != f["sha256"]:
                bad.append(f["src"])
        bundle = os.path.join(d, os.path.basename(BUNDLE))
        git("clone", "-q", "--mirror", bundle, os.path.join(d, "r.git"))
        got = git("for-each-ref", "--format=%(objectname) %(refname)", cwd=os.path.join(d, "r.git"))
        want = {ln for ln in m["heads"].splitlines() if " refs/" in ln}
        missing = sorted(want - set(got.splitlines()))
    return {"stamp": stamp, "files": len(m["files"]), "sha_bad": bad, "refs": len(want), "refs_missing": missing}


def main() -> None:
    from dotenv import load_dotenv

    os.environ.update(
        MONGO_URL="mongodb://127.0.0.1:9", DB_NAME="ob_no_db"
    )  # supa imports db; this tool never uses one
    load_dotenv(os.environ.get("OB_ENV_FILE") or "/app/backend/.env", override=False)
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["scan", "upload", "list", "restore-check"])
    cmd = ap.parse_args().cmd
    if cmd == "scan":
        found = scan_all()
        print("\n".join(found) or f"scan clean: {len(sources())} files")
        sys.exit(1 if set(found) - KNOWN else 0)
    if not preview_project():
        sys.exit("offbox: not the preview project")
    prefix()  # preview env + in-process host mark, before any Supabase call
    out = {"upload": upload, "list": lambda: {"stamps": stamps()}, "restore-check": restore_check}[cmd]()
    print(json.dumps(out, indent=1))
    if cmd == "restore-check" and (out["sha_bad"] or out["refs_missing"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
