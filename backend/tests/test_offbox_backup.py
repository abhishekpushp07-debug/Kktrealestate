import gzip
import os
import subprocess

from tools import offbox_backup as ob


def test_never_sends_env_credentials_or_dumps():
    for p in [
        "/app/backend/.env",
        "/x/.env.local",
        "/app/memory/test_credentials.md",
        "/root/a.archive",
        "/r/x.bson.gz",
    ]:
        assert not ob.allowed(p)
    for p in ["/root/gr/kkt_branches.bundle", "/app/memory/forkpack/stack_r7_to_oa2.patch.gz", "/root/HANDOFF_1.md"]:
        assert ob.allowed(p)


def test_scan_finds_patterns_and_live_values_also_inside_gzip(monkeypatch):
    monkeypatch.setenv("FAKE_API_KEY", "v" * 24)
    vals = ob.live_values()
    jwt = b".".join(
        [b"ey" + b"JhbGciOiJIUzI1NiJ9", b"ey" + b"JzdWIiOiJ4eHh4eHh4In0", b"c2lnbmF0dXJlc2lnbmF0dXJl"]
    )  # no literal
    assert ob.scan_bytes(b"token " + jwt, vals) == ["jwt"]
    assert ob.scan_bytes(gzip.compress(b"x=" + b"v" * 24), vals) == ["live-secret-value"]
    assert ob.scan_bytes(b"clean text", vals) == []


def test_scan_bundle_reports_path_and_pattern_never_the_value(tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_SECRET", "s3cr3t-value-0123456789")
    r = tmp_path / "r"
    subprocess.run(["git", "init", "-q", str(r)], check=True)
    (r / ".env").write_text("K=s3cr3t-value-0123456789\n")
    (r / "a.txt").write_text("ok\n")
    for cmd in (
        ["add", "-A"],
        ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
        ["rm", "-q", ".env"],
    ):
        subprocess.run(["git", *cmd], cwd=r, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "rm"], cwd=r, check=True)
    subprocess.run(["git", "bundle", "create", "-q", str(tmp_path / "b.bundle"), "--all"], cwd=r, check=True)
    found = ob.scan_bundle(str(tmp_path / "b.bundle"))
    assert found == ["live-secret-value: .env", "path-ever-committed: .env"]
    assert not any("s3cr3t" in f for f in found)


def test_parts_split_by_file_limit_and_keep_policy():
    mb = 1 << 20
    assert ob.parts(10 * mb, 4 * mb) == [(0, 3 * mb), (3 * mb, 3 * mb), (6 * mb, 3 * mb), (9 * mb, mb)]
    assert ob.parts(0, 4 * mb) == [(0, 0)]
    assert ob.KEEP == 1
    assert ob.fits(174 * mb, 100 * 1024 * mb)
    assert not ob.fits(174 * mb, 1024 * mb)  # free 1 GB plan: 2 x 174 MB > 10 %


def test_refuses_unless_supabase_url_is_the_preview_project(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://abcdefghij.supabase.co")
    monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", "abcdefghij")
    assert ob.preview_project()
    for url, ref in [
        ("https://zzzzzzzzzz.supabase.co", "abcdefghij"),
        ("https://abcdefghij.supabase.co", ""),
        ("", "abcdefghij"),
        ("https://abcdefghij.evil.io", "abcdefghij"),
    ]:
        monkeypatch.setenv("SUPABASE_URL", url)
        monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", ref)
        assert not ob.preview_project()


def test_main_exits_before_any_supabase_call_when_not_preview(monkeypatch):
    import sys

    import pytest

    monkeypatch.setenv("OB_ENV_FILE", "/nonexistent")
    monkeypatch.setenv("MONGO_URL", os.environ["MONGO_URL"])  # main() points these at a dead DB; teardown restores them
    monkeypatch.setenv("DB_NAME", os.environ["DB_NAME"])
    monkeypatch.setenv("SUPABASE_URL", "https://zzzzzzzzzz.supabase.co")
    monkeypatch.setenv("SUPABASE_PREVIEW_PROJECT_REF", "abcdefghij")
    monkeypatch.setattr(sys, "argv", ["offbox_backup", "list"])
    monkeypatch.setattr(ob, "stamps", lambda: pytest.fail("a Supabase call was made"))
    with pytest.raises(SystemExit, match="offbox: not the preview project"):
        ob.main()


# ---- OB2: never a stale bundle ----
def _repo(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    repo.mkdir()
    g = ["git", "-c", "user.name=ob2", "-c", "user.email=ob2@lab", "-c", "init.defaultBranch=main"]
    subprocess.run([*g, "init", "-q", str(repo)], check=True)

    def run(*a, date=None):
        env = {**os.environ, **({"GIT_COMMITTER_DATE": date} if date else {})}
        return subprocess.run([*g, *a], cwd=repo, check=True, capture_output=True, env=env)

    (repo / "f.txt").write_text("one")
    run("add", "f.txt")
    run("commit", "-qm", "one")
    run("tag", "-a", "phase-one", "-m", "one")
    monkeypatch.setattr(ob, "REPO", str(repo))
    monkeypatch.setattr(ob, "BUNDLE", str(tmp_path / "b.bundle"))
    return run


def test_a_tag_made_after_the_bundle_is_refused_or_rebuilt(tmp_path, monkeypatch):
    import pytest

    run = _repo(tmp_path, monkeypatch)
    assert ob.fresh_bundle(rebuild=True)["bundle"] == "rebuilt"  # no bundle yet
    assert ob.fresh_bundle(rebuild=False)["bundle"] == "verified"
    run("tag", "-a", "phase-two", "-m", "two", date="2030-01-01T00:00:00Z")  # a new tag after the bundle was built
    with pytest.raises(SystemExit) as e:
        ob.fresh_bundle(rebuild=False)
    assert "stale bundle" in str(e.value) and "refs/tags/phase-two" in str(e.value)
    got = ob.fresh_bundle(rebuild=True)
    assert got["bundle"] == "rebuilt" and got["newest_tag"] == "phase-two" and got["ref_count"] == 3
    assert ob.local_refs() <= ob.bundle_refs(ob.BUNDLE)


def test_a_branch_moved_after_the_bundle_is_stale(tmp_path, monkeypatch):
    run = _repo(tmp_path, monkeypatch)
    ob.fresh_bundle(rebuild=True)
    (tmp_path / "repo" / "f.txt").write_text("two")
    run("commit", "-qam", "two")
    assert [m.split(" ", 1)[1] for m in ob.stale(ob.BUNDLE, ob.local_refs())] == ["refs/heads/main"]


def test_upload_with_verify_only_stops_before_the_scan_and_any_supabase_call(tmp_path, monkeypatch):
    import pytest

    run = _repo(tmp_path, monkeypatch)
    ob.fresh_bundle(rebuild=True)
    run("tag", "-a", "phase-two", "-m", "two")
    monkeypatch.setattr(ob, "scan_all", lambda: pytest.fail("scanned a stale bundle"))
    monkeypatch.setattr(ob, "ensure_bucket", lambda: pytest.fail("a Supabase call was made"))
    with pytest.raises(SystemExit, match="stale bundle"):
        ob.upload(rebuild=False)


def test_restore_check_compares_with_for_each_ref_at_upload_time(tmp_path, monkeypatch):
    _repo(tmp_path, monkeypatch)
    fresh = ob.fresh_bundle(rebuild=True)
    m = {"heads": "", "for_each_ref": fresh["refs"], "ref_count": fresh["ref_count"], "newest_tag": fresh["newest_tag"]}
    ok = ob.compare_refs(m, ob.bundle_refs(ob.BUNDLE))
    assert ok["refs_missing"] == [] and ok["refs"] == 2 and ok["newest_tag"] == "phase-one"
    short = ob.compare_refs(m, set(sorted(ob.bundle_refs(ob.BUNDLE))[:1]))
    assert len(short["refs_missing"]) == 1
