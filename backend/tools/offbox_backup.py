"""OB: off-box dev backup of the git bundle + forkpack + handoff notes to Supabase (REQ-1354…1360).

python -m tools.offbox_backup scan|upload|list|restore-check [--require-fresh]   (run from backend/, preview env only)
python -m tools.offbox_backup --verify-only        bundle freshness only: prints, exits 0 / 1, no Supabase call at all

OB2: upload never sends a stale bundle. Before the scan it checks the bundle holds every local branch and tag of REPO at
its current SHA; if not it rebuilds the all-refs bundle (or, with --require-fresh, refuses). The manifest records the
for-each-ref list, the ref count and the newest tag at upload time; restore-check compares the restored refs with it.
OB2-r1: a stamp is COMPLETE when its manifest and every part the manifest lists are stored. restore-check uses the newest
complete stamp and reports the others as "partial, ignored". Upload first cleans older partial stamps, and prunes the
previous good stamp only after the new stamp verifies complete.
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
REPO = "/app"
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


def local_refs(repo: str | None = None) -> set[str]:
    """Every branch and tag of the repo as "<sha> <refname>", the form `git bundle list-heads` prints."""
    out = git("for-each-ref", "--format=%(objectname) %(refname)", "refs/heads", "refs/tags", cwd=repo or REPO)
    return set(out.splitlines())


def bundle_refs(bundle: str) -> set[str]:
    return {ln for ln in git("bundle", "list-heads", bundle).splitlines() if " refs/" in ln}


def newest_tag(repo: str | None = None) -> str:
    return git("for-each-ref", "--sort=-creatordate", "--count=1", "--format=%(refname:short)", "refs/tags",
               cwd=repo or REPO).strip()  # fmt: skip


def stale(bundle: str, want: set[str]) -> list[str]:
    """Local refs the bundle lacks (absent, or at another SHA); every ref when there is no bundle."""
    return sorted(want - bundle_refs(bundle)) if os.path.isfile(bundle) else sorted(want)


def fresh_bundle(rebuild: bool = True) -> dict:
    """The bundle holds every local branch and tag at its current SHA, or is rebuilt from --all, or the tool stops."""
    want = local_refs()
    missing, how = stale(BUNDLE, want), "verified"
    if missing and rebuild:
        tmp = BUNDLE + ".new"
        git("bundle", "create", tmp, "--all", cwd=REPO)
        git("bundle", "verify", tmp, cwd=REPO)
        os.replace(tmp, BUNDLE)
        missing, how = stale(BUNDLE, want), "rebuilt"
    if missing:
        sys.exit(f"STOP: stale bundle {BUNDLE}: {len(missing)} of {len(want)} local refs missing or at another SHA, "
                 f"e.g. {', '.join(m.split(' ', 1)[1] for m in missing[:5])}; not uploaded")  # fmt: skip
    return {"bundle": how, "refs": sorted(want), "ref_count": len(want), "newest_tag": newest_tag()}


def verify() -> dict:
    """Freshness of the bundle against every local branch and tag; reads git only."""
    want = local_refs()
    missing = stale(BUNDLE, want)
    return {"fresh": not missing, "bundle": BUNDLE, "ref_count": len(want), "missing": len(missing),
            "examples": [m.split(" ", 1)[1] for m in missing[:5]], "newest_tag": newest_tag()}  # fmt: skip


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


def new_stamp() -> str:
    return time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())


def manifest_of(stamp: str) -> dict | None:
    import supa

    try:
        return json.loads(supa.get_sync(BUCKET, f"{prefix()}{stamp}/manifest.json")[0])
    except (supa.ApiError, ValueError):  # absent or unreadable → the stamp is not complete
        return None


def complete(stamp: str) -> bool:
    """The manifest and every part it lists are stored under the stamp."""
    names = {o["name"] for o in ls(f"{prefix()}{stamp}/")}
    m = "manifest.json" in names and manifest_of(stamp)
    return bool(m) and {k.rsplit("/", 1)[1] for f in m["files"] for k in f["parts"]} <= names


def drop(stamp: str) -> None:
    import supa

    asyncio.run(supa.delete(BUCKET, [f"{prefix()}{stamp}/{o['name']}" for o in ls(f"{prefix()}{stamp}/")]))


def states() -> dict[str, bool]:
    return {s: complete(s) for s in stamps()}


def upload(rebuild: bool = True) -> dict:
    import supa

    fresh = fresh_bundle(rebuild)  # before the scan: the scanned and uploaded bundle is the current one
    found = set(scan_all())
    if found - KNOWN:
        sys.exit("STOP: secret scan found\n" + "\n".join(sorted(found - KNOWN)))
    if not fits(sum(os.path.getsize(f) for f in sources()), supa.plan_bytes()):
        sys.exit("offbox: the dev backup would exceed 10 % of the Supabase plan; not uploaded")
    ensure_bucket()
    cleaned = [s_ for s_, ok in states().items() if not ok]
    for s_ in cleaned:  # an older interrupted upload: its parts go before the new upload
        drop(s_)
    stamp, limit, files = new_stamp(), supa.file_limit(), []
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
    manifest = {"stamp": stamp, "files": files, "heads": heads, "known_findings": sorted(found & KNOWN),
                "for_each_ref": fresh["refs"], "ref_count": fresh["ref_count"], "newest_tag": fresh["newest_tag"]}  # fmt: skip
    supa.put_sync(BUCKET, f"{root}/manifest.json", json.dumps(manifest, indent=1).encode(), MIMES[0])
    total = sum(x["bytes"] for x in files)
    if not complete(stamp):  # nothing is pruned: the previous good stamp stays the one restore-check uses
        sys.exit(f"STOP: the new stamp {stamp} did not verify complete; the previous stamp is kept")
    older = [old for old in stamps() if old != stamp]
    pruned = older[: max(0, len(older) + 1 - KEEP)]
    for old in pruned:
        drop(old)
    return {"stamp": stamp, "files": len(files), "bytes": total, "kept": stamps(), "bundle": fresh["bundle"],
            "ref_count": fresh["ref_count"], "newest_tag": fresh["newest_tag"], "cleaned_partial": cleaned,
            "pruned": pruned}  # fmt: skip


def restore_check() -> dict:
    """Rebuild every ref from Supabase alone into an empty /tmp folder; same commit ids as the manifest."""
    import supa

    st = states()
    good = [s_ for s_, ok in st.items() if ok]
    if not good:
        sys.exit("STOP: no complete stamp to restore")
    stamp, partial = good[-1], [s_ for s_, ok in st.items() if not ok]
    with tempfile.TemporaryDirectory(prefix="ob_restore_") as d:
        m = manifest_of(stamp)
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
    return {"stamp": stamp, "files": len(m["files"]), "sha_bad": bad, **compare_refs(m, set(got.splitlines())),
            "partial_ignored": [f"{p_} (partial, ignored)" for p_ in partial]}  # fmt: skip


def compare_refs(m: dict, got: set[str]) -> dict:
    """The restored refs against `git for-each-ref` at upload time (the manifest; old manifests: the bundle heads)."""
    want = set(m.get("for_each_ref") or {ln for ln in m["heads"].splitlines() if " refs/" in ln})
    since = sorted(local_refs() - want) if os.path.isdir(REPO) else []
    return {"refs": len(want), "refs_missing": sorted(want - got), "ref_count": m.get("ref_count"),
            "newest_tag": m.get("newest_tag"), "local_refs_changed_since_upload": len(since)}  # fmt: skip


def main() -> None:
    from dotenv import load_dotenv

    os.environ.update(
        MONGO_URL="mongodb://127.0.0.1:9", DB_NAME="ob_no_db"
    )  # supa imports db; this tool never uses one
    load_dotenv(os.environ.get("OB_ENV_FILE") or "/app/backend/.env", override=False)
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["scan", "upload", "list", "restore-check"])
    ap.add_argument("--verify-only", action="store_true", help="bundle freshness only; never uploads, no Supabase call")
    ap.add_argument("--require-fresh", action="store_true", help="upload: refuse a stale bundle instead of rebuilding")
    args = ap.parse_args()
    cmd = args.cmd
    if args.verify_only:  # before any Supabase call, whatever the command
        out = verify()
        print(json.dumps(out, indent=1))
        sys.exit(0 if out["fresh"] else 1)
    if not cmd:
        ap.error("a command is required (or --verify-only)")
    if cmd == "scan":
        found = scan_all()
        print("\n".join(found) or f"scan clean: {len(sources())} files")
        sys.exit(1 if set(found) - KNOWN else 0)
    if not preview_project():
        sys.exit("offbox: not the preview project")
    prefix()  # preview env + in-process host mark, before any Supabase call
    out = {
        "upload": lambda: upload(not args.require_fresh),
        "list": lambda: {"stamps": states()},
        "restore-check": restore_check,
    }[cmd]()
    print(json.dumps(out, indent=1))
    if cmd == "restore-check" and (out["sha_bad"] or out["refs_missing"] or out["ref_count"] in (None, 0)):
        sys.exit(1)


if __name__ == "__main__":
    main()
