# Phase OB2-r1 — backup flags say what they do; only complete stamps restore (tools only)

Branch `ob2r1` from `phase-imp2` (38bdac6), tag `phase-ob2r1` (not merged; main frozen at 8733747).

## Why
In OB2, a `--verify-only` run uploaded: with a fresh bundle it went on to a real upload. A time limit then cut it off,
which left a partial newest stamp (043624Z) in Supabase.

## The change (backend/tools/offbox_backup.py)
- **`--verify-only`:** checks bundle freshness against every local branch and tag, prints `fresh`, `ref_count`,
  `missing`, `examples` and `newest_tag`, and exits 0 or 1. It returns before the preview check and before `import supa`,
  so it makes no Supabase call of any kind, whatever command it is given with.
- **`--require-fresh`:** on `upload`, refuses a stale bundle instead of rebuilding it ("STOP: stale bundle …"); otherwise
  it uploads. Without it, upload rebuilds a stale bundle (as in OB2).
- **Complete stamp:** `manifest.json` plus every part the manifest lists are stored. `restore-check` uses the newest
  complete stamp and lists every other one as "<stamp> (partial, ignored)". `list` shows each stamp's complete flag.
- **Upload order:**
  1. Clean older partial stamps.
  2. Upload the parts, then the manifest.
  3. Verify the new stamp is complete.
  4. Only then prune the previous good stamp (keep 1).

  If the new stamp does not verify, upload stops and prunes nothing.
- **Callers:** FORK_GUIDE §D is updated. No script under /root/ka or the repo used the old flag.

## Tests (tests/test_offbox_backup.py, +3; in-memory fake Supabase)
- `--verify-only` makes zero Supabase calls. The `supa` module is replaced by None, so any import would raise, and the
  preview check fails the test if it is reached. The run exits 0 with a fresh bundle, both as `upload --verify-only` and
  bare, and exits 1 after a new tag.
- An interrupted upload, cut at its first part or after one part landed, leaves the previous good stamp. restore-check
  picks it and is clean, and the cut stamp is reported "partial, ignored".
- A newer manifest-less stamp is skipped by restore. The next upload cleans it and prunes the old good stamp after
  verifying the new one.
Targeted (after the rebase onto phase-imp2): test_offbox_backup + test_b4_backup + test_phase_z1_backup + format /
static / lab-guard gates **44 passed**. No full suite (tools only).
