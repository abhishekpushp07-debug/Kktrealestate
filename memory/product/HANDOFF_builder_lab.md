# Builder lab handoff: scripts and how to run gates (copied from /root, 2026-12-05)

`/root` may not survive a fork. This file keeps everything a new builder needs to rebuild the lab. **A fork re-creates /app/.git with ONE commit; only the working tree and /root survive** (2026-12-05: main became `a6bdb26`, every branch and tag was lost, phase GR restored them). Merge or bundle unmerged branches before any fork: `git -C /app bundle create /root/gr/kkt_branches.bundle --all`.

## 0. After a fork: rebuild the worktrees

- **Disk: /root and /app are ONE device (nvme0n5, ~9.8 GB, with /data/db = the preview mongod on it too).** Heavy lab scratch (mongo copies/dumps, private mongod dbpaths, PDF/Excel outputs) goes on **/var/lib/kkt_lab** (overlay, ~26 GB, not durable). Worktrees stay in /root, **≤ 2** (≤ 3 only during a release candidate); a worktree is removed when its pocket is tagged. Below 1.5 GB free on /app the books answer 507 DISK_LOW (seen 2026-12-17: a gate run with 12 false failures at 1.1 GB free).

**Git state after phase GR5 (fork #6, 2026-12-18 20:31–21:00 UTC; preview https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com, env_slug `kkt-erp-fork--2bt8g00f`, Expo https://kkt-erp-fork--2bt8g00f.expo.preview.emergentagent.com).** Every ref was fetched from `/root/gr/kkt_branches.bundle` (08:50 UTC) at its old SHA; only main and mem1 are new:

| Ref | Tag object | Commit | Note | Worktree |
|---|---|---|---|---|
| main | – | 193ebf49 | merge `-s ours`: parents 2019553 ("post fork init") + 7bc905e5 (release 12.2.1); tree = 2019553's (9015f8d5) | /app |
| phase-gr5 | c8ee01e5 | 193ebf49 | GR5 join (names 2019553 and 7bc905e5) | – |
| phase-release-12.2.1 | (lightweight) | 7bc905e5 | last release (2nd-parent side of main) | – |
| mem1 | – | b4cbff28 | MEM1 rebuilt (was 8c1a18c6): only backend/tests/test_ci_build.py | /root/mem1wt (sparse, clean) |
| 202 other refs | – | as in the bundle | 81 branches + 121 tags, unchanged SHAs (forkpack tags.txt / branches.txt) | – |

- Local refs 206 (83 branches + 123 tags). Off-box stamp 20261218T204053Z (ref_count 206, newest_tag phase-gr5). Pre-GR5 bundle kept as `/root/gr/kkt_branches_fork6_pre.bundle`. Dead fork-#6 folder: `/root/old_wt6/mem1wt` (read-only; seal `cd /root/old_wt6 && sha256sum -c --quiet /root/gr/old_wt6_seal.sha256`; never run git inside). Its uncommitted files: `/root/gr5/mem1wt_uncommitted/`. Report: memory/qa/phaseGR5/gr5_report.md.
- The rebuild (branch first, then the file copied from the dead folder):
```
git -C /app worktree prune
git -C /app worktree add --no-checkout -b mem1 /root/mem1wt phase-gr5
git -C /root/mem1wt sparse-checkout set --no-cone '/*' '!/memory/qa/phase3r/'
git -C /root/mem1wt checkout -q mem1
cp /app/backend/.env /root/mem1wt/backend/.env; cp /app/frontend/.env /root/mem1wt/frontend/.env
ln -s /app/frontend/node_modules /root/mem1wt/frontend/node_modules
cp -p /root/old_wt6/mem1wt/backend/tests/test_ci_build.py /root/mem1wt/backend/tests/ && git -C /root/mem1wt commit -m "MEM1 (rebuilt …)" -- backend/tests/test_ci_build.py
```

(History) **Git state after phase GR4 (fork #5, 2026-12-16 11:50–12:05 UTC; preview https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com, env_slug `kkt-realty--40ju7ct1`).** Every ref was fetched from `/root/gr/kkt_branches.bundle` (11:04 UTC) at its old SHA, so all hashes below are the pre-fork ones; only main is new:

| Ref | Tag object | Commit | Note | Worktree |
|---|---|---|---|---|
| main | – | e062b7c | merge `-s ours`: parents f888570 ("post fork init") + 81dbceb (old main); tree = f888570's (e78e69a) | /app |
| phase-gr4 | 9359a96 | e062b7c | GR4 join (names f888570 and 81dbceb) | – |
| phase-release-12.0.4 | e0f2b2a | b9a3d76 | last release on the old line (2nd-parent side of main) | – |
| bkal1 | – | f7027f0 | P14 L1 draft, unmerged | /root/bkal1wt (sparse, clean) |
| 163 other refs | – | as in the bundle | 64 branches + 99 tags, unchanged SHAs (forkpack tags.txt / branches.txt) | – |

- Local refs 167 (66 branches + 101 tags). Off-box stamp 20261216T115434Z (ref_count 167, newest_tag phase-gr4). Pre-GR4 bundle kept as `/root/gr/kkt_branches_fork5_pre.bundle`.
- Dead fork-#5 folder: `/root/old_wt5/bkal1wt` (read-only; seal `cd /root/old_wt5 && sha256sum -c --quiet /root/gr/old_wt5_seal.sha256`; never run git inside). Its uncommitted files: `/root/gr4/bkal1wt_uncommitted/`.
- The fork-#5 rebuild of the worktree (same recipe as the block below, with `--no-checkout` first so the sparse rule applies before files are written):
```
git -C /app worktree prune
git -C /app worktree add --no-checkout /root/bkal1wt bkal1
git -C /root/bkal1wt sparse-checkout set --no-cone '/*' '!/memory/qa/phase3r/'
git -C /root/bkal1wt checkout -q bkal1
cp /app/backend/.env /root/bkal1wt/backend/.env; cp /app/frontend/.env /root/bkal1wt/frontend/.env
ln -s /app/frontend/node_modules /root/bkal1wt/frontend/node_modules
```

(History) Git state after phase GR3 (fork #4, 2026-12-06 18:49–19:05 UTC; preview https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com, env_slug `owner-app-restore--8bh5oyu4`), stacked main → bk2 → oa1 → oa2, one commit each, plus 10 oa2-r1 commits on oa2 (tip **99c8f00** = phase-oa2-r1; old 4c88561 after fork #3). Main cd3112c = R7 app code + TF test work + docs:

| Tag | Tag object | Commit | Older hashes (orig; fork #1; fork #3) | Branch | Worktree |
|---|---|---|---|---|---|
| phase-release-7 | 296d616 | cd3112c | e82003a; a6bdb26; 95ea52b | main | /app |
| phase-bk2 | 514c719 | 77d429b | c17c937; f77f19e; 4e207ce | bk2 | (none) |
| phase-oa1 | c9484f9 | 076e6f7 | f95a751; c38064f; 58f68c0 | oa1 | (none) |
| phase-oa2 | dbf8d3c | be43177 | aaa9f24; e083069; f624c50 | oa2 | /root/oa2wt (sparse) |
| phase-oa2-r1 | 3b97a34 | 99c8f00 | f025368; 4c88561 (tag 7c1e1a2) | oa2 tip | /root/oa2wt (clean) |

- Durable copy: `/root/gr/kkt_branches.bundle` (main cd3112c, bk2, oa1, oa2 + the 5 tags; written by GR3 2026-12-06). Refresh after every new tag. Older bundles: `/root/gr/kkt_branches_fork3.bundle` (95ea52b-rooted), `/root/gr/kkt_branches_fork2.bundle` (a6bdb26-rooted).
- Fork-#3 folder: `/root/old_wt3/oa2wt` (read-only, seal `/root/gr/old_wt3_seal.sha256` + `.links`; `cd /root/old_wt3 && sha256sum -c --quiet /root/gr/old_wt3_seal.sha256`). Never run git inside it.
- GR3 test recipe (same as GR2, private mongod on overlay, lab copy kkt_oa2_src → kkt_gr3_src, sa|rs): `/root/gr3/suites.sh` (copy in memory/qa/phaseGR3/). GR3 tree-proof scripts: `tree_proof.py`, `wt_vs_tree.py`, `classify.py` (same folder).
- Fork-#2 folders: `/root/old_wt2/{bk2wt,oa1wt,oa2wt}` (read-only, seal `/root/gr/old_wt2_seal.sha256`; `cd /root/old_wt2 && sha256sum -c --quiet /root/gr/old_wt2_seal.sha256`). /root/old_wt (fork #1) was deleted in GR2.
- GR2 test recipe (private mongod on overlay, lab copy of kkt_oa2_src, sa|rs): `/root/gr2/suites.sh` (copy in memory/qa/phaseGR2/).
- OA2-r1 finish lab (private mongod on overlay + fresh kkt_volume copy per run, overload ×3 per worker count, gate races, keep-alive repro): `/root/oa2r1f/` (copies in oa2's memory/qa/phaseOA2/r1/finish/scripts/).
- **PREFERRED after a fork: `/app/memory/forkpack/`** (gzip patch series phase-release-7..oa2, 13 commits, regenerated by GR3 on cd3112c and proven to rebuild oa2's tree exactly; plus the r1 evidence and /root scripts). Exact commands: `/app/memory/forkpack/README.md`. Use `git am --3way` onto the NEW main, because after a fork the bundle's history (rooted at the old post-fork commit, now cd3112c) is unrelated to the new main. GR3 compared in a scratch bare clone OUTSIDE /app (`git clone --bare <bundle> /root/gr3/old.git`); never fetch an old bundle into /app/.git.
- Bundle fallback, to compare or to regenerate patches: `git clone --bare /root/gr/kkt_branches.bundle /root/grN/old.git` (OUTSIDE /app; never fetch an old bundle into /app/.git), then `git -C /root/grN/old.git format-patch --stdout phase-release-7..oa2`.
- If even the bundle is gone, re-run the GR restore from the folders: `/root/gr/build.py` (plumbing only, never touches main) + `/root/gr/manifest_check.py` (SHA-256, 0 unexplained). Pre-fork folders: `/root/old_wt2/` (fork-#2 folders, read-only, seal `/root/gr/old_wt2_seal.sha256`; `cd /root/old_wt2 && sha256sum -c --quiet /root/gr/old_wt2_seal.sha256`; the fork-#1 `/root/old_wt/` was deleted in GR2).
- Never run git inside a folder whose `.git` file points at a missing `/app/.git/worktrees/*`.
```
git -C /app worktree prune
git -C /app worktree add /root/oa2wt oa2        # (and bk2 → /root/bk2wt, oa1 → /root/oa1wt)
cp /app/backend/.env /root/oa2wt/backend/.env
cp /app/frontend/.env /root/oa2wt/frontend/.env
ln -s /app/frontend/node_modules /root/oa2wt/frontend/node_modules
git -C /root/oa2wt sparse-checkout set --no-cone '/*' '!/memory/qa/phase3r/'   # disk: skips ~110 MB of old traces/videos
mkdir -p /var/lib/kkt_lab
```
- Disk (2026-12-05, after GR): /app and /root share one ~10 GB disk; keep ≥ 1.5 GB free. Each full worktree is ~365 MB (~255 MB sparse), the bundle ~150 MB.
- Known after fork #2/#3 (history): `test_format_gate::test_backend_ruff_format_clean` failed on restored branches because of the fork's host rewrite. Since fork #4 main carries TF (fork-proof tests): format gate + round3 D4 PASS on oa2 (GR3).

## 1. Lab databases (in the preview Mongo, never the preview DB `test_database`)
- Seen on 2026-12-05:
  - kkt_r5_src (57 MB): the live-like source for production-boot tests.
  - kkt_volume (182 MB): volume data, 1500 bookings.
  - kkt_oa2_src, kkt_cx_src, kkt_bk2_boot, kkt_oa2_diag, kkt_test, kkt_test_migtest.
- After a fork they may be missing. If `kkt_r5_src` is gone, rebuild a live-like copy from the volume or seed tooling. See memory/qa/release6, release7 (`tools/lab/r6_boot.py`, `r5_boot`) and the qa/phaseMC1 boot notes.
- The preview DB is `test_database`. Lab tools must bind DB_NAME before import and refuse to run against `test_database`.

## 2. Scratch server: `/root/bk2_srv.sh TREE DB PORT [MONGO_URL]`
```
# usage: bk_srv.sh TREE DB PORT [MONGO_URL]
cd $1/backend && set -a && . /app/backend/.env && set +a
[ -n "$4" ] && export MONGO_URL="$4"
pkill -f "port $3" ; sleep 1
DB_NAME=$2 KKT_PREVIEW_DB=$2 MONGO_MAX_POOL=20 API_MAX_INFLIGHT=${INFLIGHT:-256} LOGIN_RATE_LIMIT_BYPASS_TOKEN=kkt-test-bypass-local nohup /root/.venv/bin/uvicorn server:app --host 127.0.0.1 --port $3 > /var/lib/kkt_lab/bk2_srv_$3.log 2>&1 &
for i in $(seq 90); do curl -sf localhost:$3/api/health > /dev/null && break; sleep 2; done; echo up $3
```
`/root/bk_srv.sh` is the same script; merge_check.sh calls it by that name.

## 3. Replica-set copy: `/root/bk2_rs.sh SRC_DB DST_DB`
```
set -a; . /app/backend/.env; set +a
D=/var/lib/kkt_lab/bk2_rs; P=27029
if ! mongosh --port $P --quiet --eval 1 >/dev/null 2>&1; then
  rm -rf $D; mkdir -p $D
  prlimit --nofile=1048576:1048576 mongod --replSet rsbk --port $P --dbpath $D --bind_ip 127.0.0.1 --wiredTigerCacheSizeGB 1 --fork --logpath $D/mongod.log > /dev/null
  mongosh --port $P --quiet --eval 'rs.initiate({_id:"rsbk",members:[{_id:0,host:"127.0.0.1:'$P'"}]})' > /dev/null; sleep 5
fi
mongodump --uri="$MONGO_URL" --db=$1 --archive --quiet | mongorestore --uri="mongodb://127.0.0.1:$P/?replicaSet=rsbk" --archive --quiet --drop --nsFrom="$1.*" --nsTo="$2.*"
mongosh --port $P --quiet "$2" --eval 'print("rs copy", db.bookings.countDocuments({}), db.flats.countDocuments({}))'
```

## 4. After each merge into main: `/root/merge_check.sh NAME`
```
#!/bin/bash
# After each merge into /app main: restart preview, health shows HEAD, SERVED == FRESH, isolation proof on a scratch copy.
N=$1; O=/root/merge/$N; mkdir -p $O
cd /app/backend && set -a && . ./.env && set +a
HEAD=$(git -C /app rev-parse --short HEAD)
sudo supervisorctl restart backend frontend > $O/restart.txt 2>&1
for i in $(seq 1 120); do curl -sf localhost:8001/api/health > $O/health.json 2>/dev/null && break; sleep 5; done
for i in $(seq 1 120); do [ "$(curl -s -o /dev/null -w '%{http_code}' localhost:3000/)" = "200" ] && break; sleep 5; done
python3 -c "import json;d=json.load(open('$O/health.json'));print('health', d['status'], 'db', d['db'], 'build', d.get('build'), 'HEAD $HEAD', 'MATCH' if d.get('build')=='$HEAD' else 'MISMATCH')" | tee $O/summary.txt
curl -s -o /dev/null -w "openapi %{http_code}\n" localhost:8001/api/openapi.json | tee -a $O/summary.txt
bash tools/served_build_check.sh 2>&1 | tail -2 | tee -a $O/summary.txt
P=kkt_merge_proof
[ "$P" = "$DB_NAME" ] && { echo "refused"; exit 2; }
mongodump --uri="$MONGO_URL" --db=$DB_NAME --archive --quiet | mongorestore --uri="$MONGO_URL" --archive --quiet --drop --nsFrom="$DB_NAME.*" --nsTo="$P.*"
bash /root/bk_srv.sh /app $P 8035 > /dev/null
DB_NAME=$P timeout 3600 /root/.venv/bin/python tools/isolation_proof.py --base http://127.0.0.1:8035 --db $P \
  --a TS7101:9876571001:582913 --b TS7202:9876572002:582913 --staff TS7101:9710100001:605918 --out $O/proof > $O/proof.log 2>&1
pkill -f "port 8035"
grep -E "GET routes|Leaks|5xx" $O/proof.md | cut -c1-200 | tee -a $O/summary.txt
mongosh --quiet "$MONGO_URL/$P" --eval 'db.dropDatabase().ok' > /dev/null
```

## 5. pytest in a worktree: `/root/bkpytest.sh`
```
cd /root/bkwt/backend && set -a && . ./.env && set +a && export DB_NAME=${BK_DB:-kkt_wt_src} KKT_PREVIEW_DB=${BK_DB:-kkt_wt_src}
exec /root/.venv/bin/python -m pytest -q -p no:cacheprovider "$@"
```

## 6. The previous builder's OA2 handoff (verbatim from /root/HANDOFF_oa2.md)
**State then:** /app frozen at e82003a (Release 7). Branches bk2 (phase-bk2 c17c937, now f77f19e) and oa1 (phase-oa1 f95a751, now c38064f) are stacked; oa1 branches off bk2. Each worktree has an untracked backend/.env copied from /app, and frontend/node_modules is a symlink to /app's.

**Starting OA2:**
- `git -C /app worktree add -b oa2 /root/oa2wt phase-oa1`
- copy the .env files and symlink node_modules, as in §0.

**Patterns that work:**
- **Gate script:** `backend/tools/lab/oa1_gate.sh` on the oa1 branch; the OA2 version is `/root/oa2/oa2_gate_run3.sh`. Its steps are resumable:
  - lab;
  - grep;
  - browser;
  - speed ×3: `tools/lab/r3_speed_ab.py --r1 <base>/backend --cur <tree>/backend`;
  - golden and fin: record against the base tag, compare, plus a base-vs-base control;
  - isolation proof: `tools/isolation_proof.py`;
  - suites in both modes: `tools/lab/r2_shards.sh sa|rs`;
  - live-like boot: `tools/lab/bk2_boot.py --src kkt_r5_src --base-tree <base worktree>`, with a per-pocket expected-writes list (OA2 added it; see `/root/oa2wt/memory/qa/phaseOA2/boot_expected.json`).
- **Scratch servers:** `bash /root/bk2_srv.sh <tree> <db> <port>`, with the rate-limit bypass token `kkt-test-bypass-local`. The replica set comes from `/root/bk2_rs.sh`.
- **Owner-app device access in labs:** `tools/lab/oa1_lab.py`.
  - It gives KKT users a B3 PIN login in the lab DB: owner 9000000001, admin 9000000002, accounts 9000000003, partner `projectadmin@kkt.in` 9000000004, PIN 582913.
  - It gets the Owner's website session from `tools/mint_test_session.py`, then POSTs `/api/auth/refresh` with `{"refresh_token": kkt_rt}`.
  - It links, approves and polls to get device keys.
  - Each link request needs a distinct `X-Forwarded-For: "a.b.c.d, 10.0.0.1, 10.0.0.2"`, because of the 10-a-minute per-IP limit.
- **Docs:** edit `backend/tools/owner_app_docs.py`; each endpoint has `"live": True/False`. Run `python -m tools.owner_app_docs --write`, then `--check`. `tests/test_oa0_docs.py` compares the live `/owner-app/v1` routes with the contract's live endpoints.
- **Code:**
  - `routers/owner_app.py`: `device()` checks the key and revocation; `owner` and `boss` guard the website routes; the engine calls live here.
  - `services/owner_app.py`: hashes, history rows and the HOME_ONLY permission set.

**Gotchas:**
- `/var/lib/kkt_lab` is not durable; a container restart wipes it.
- `mongorestore --drop` does not drop collections missing from the source. Drop the target DB first.
- Never edit a gate script while it runs.
- Static gates that new routes trip:
  - `test_format_gate`: ruff format, imports, lines ≤ 160.
  - `test_permission_matrix`: OPEN_EXACT for routes that check keys in code; regenerate by deleting `security/permission_matrix.json`.
  - `test_phase_4` PUBLIC_PREFIXES.
  - `test_audit_history`: a mutation handler calls `write_audit` directly or through a helper in the same module.
  - `test_mc0_scope`: `memory/qa/phaseMC0/data_map.json` routes and collections.
  - `test_index_snapshot`: `python -m tools.index_snapshot --write`.
  - `test_openapi`: `python -m tools.openapi_snapshot --write`.
  - `test_no_hardcoded_credentials`: labs read `TEST_PASSWORD` from env.
  - `test_mc2_company`: home-only permissions.
- Known flake: `test_connection_matrix_all_green` under load. It passes alone (780/780).
- OA2 gate note: lab servers must wait for their startup tasks and run without the scheduler, because the dues catch-up moved figures in the middle of a tie-out (commit 8e59e47). The shared lab mongod's open-file limit was raised.
