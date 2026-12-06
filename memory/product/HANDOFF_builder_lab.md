# Builder lab handoff: scripts and how to run gates (copied from /root, 2026-12-05)

`/root` may not survive a fork. This file keeps everything a new builder needs to rebuild the lab. **A fork re-creates /app/.git with ONE commit; only the working tree and /root survive** (2026-12-05: main became `a6bdb26`, every branch and tag was lost, phase GR restored them). Merge or bundle unmerged branches before any fork: `git -C /app bundle create /root/gr/kkt_branches.bundle --all`.

## 0. After a fork: rebuild the worktrees
Git state after phase GR2 (fork #3, 2026-12-06 13:20 UTC; preview https://owner-app-restore--8bh5oyu4.preview.emergentagent.com), stacked main → bk2 → oa1 → oa2, one commit each, plus 10 oa2-r1 commits on oa2 (tip **4c88561** = phase-oa2-r1 since 2026-12-06 14:07; the 8 rebuilt ones end at bfb79f1, old f025368):

| Tag | Tag object | Commit | Older hashes (orig; after fork #1) | Branch | Worktree |
|---|---|---|---|---|---|
| phase-release-7 | 4cbbb65 | 95ea52b | e82003a; a6bdb26 | main | /app |
| phase-bk2 | 6e67061 | 4e207ce | c17c937; f77f19e | bk2 | (none) |
| phase-oa1 | 4ad7fec | 58f68c0 | f95a751; c38064f | oa1 | (none) |
| phase-oa2 | 031c136 | f624c50 | aaa9f24; e083069 | oa2 | /root/oa2wt (sparse) |
| phase-oa2-r1 | 7c1e1a2 | 4c88561 | (new) | oa2 tip | /root/oa2wt (clean) |

- Durable copy: `/root/gr/kkt_branches.bundle` (main, bk2, oa1, oa2 + the 5 tags; refreshed 2026-12-06 14:07, oa2 = 4c88561). Refresh after every new tag. Old fork-#2 bundle: `/root/gr/kkt_branches_fork2.bundle`.
- Fork-#2 folders: `/root/old_wt2/{bk2wt,oa1wt,oa2wt}` (read-only, seal `/root/gr/old_wt2_seal.sha256`; `cd /root/old_wt2 && sha256sum -c --quiet /root/gr/old_wt2_seal.sha256`). /root/old_wt (fork #1) was deleted in GR2.
- GR2 test recipe (private mongod on overlay, lab copy of kkt_oa2_src, sa|rs): `/root/gr2/suites.sh` (copy in memory/qa/phaseGR2/).
- OA2-r1 finish lab (private mongod on overlay + fresh kkt_volume copy per run, overload ×3 per worker count, gate races, keep-alive repro): `/root/oa2r1f/` (copies in oa2's memory/qa/phaseOA2/r1/finish/scripts/).
- **PREFERRED after a fork: `/app/memory/forkpack/`** (gzip patch series phase-release-7..oa2, 11 commits, proven to rebuild oa2's tree exactly; plus the uncommitted lab diff, r1 evidence and /root scripts). Exact commands: `/app/memory/forkpack/README.md`. Use `git am --3way` onto the NEW main, because after a fork the bundle's history (rooted at a6bdb26) is unrelated to the new main.
- Bundle fallback, to compare or to regenerate patches: `git -C /app fetch /root/gr/kkt_branches.bundle 'refs/heads/oa2:refs/heads/old-oa2' 'refs/tags/phase-release-7:refs/tags/old-r7'`, then `git format-patch old-r7..old-oa2`.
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
- Known after the fork: `test_format_gate::test_backend_ruff_format_clean` fails on main and on all restored branches (the fork's host rewrite left 5 test files un-wrapped; pre-fork trees pass). Not a restore difference.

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
