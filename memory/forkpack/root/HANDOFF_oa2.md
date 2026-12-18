# Handoff for phase-oa2 (from web_app_dev_2)

**State:** /app is frozen at e82003a (Release 7) and untouched. These branches are stacked on /app's git, and none is merged:

| Branch | Tag | Commit |
|---|---|---|
| bk2 | phase-bk2 | c17c937 |
| oa1 | phase-oa1 | f95a751 |

`oa1` branches off `bk2`. Worktrees: /root/bk2wt and /root/oa1wt. Each has an untracked backend/.env copied from /app; frontend/node_modules is a symlink to /app's.

## To start OA2
- `git -C /app worktree add -b oa2 /root/oa2wt phase-oa1`
- `cp /app/backend/.env /root/oa2wt/backend/.env`
- `cp /app/frontend/.env /root/oa2wt/frontend/.env`
- `ln -s /app/frontend/node_modules /root/oa2wt/frontend/node_modules`

## Patterns that already work (copy them)
**Gate script:** `backend/tools/lab/oa1_gate.sh` on the oa1 branch runs these steps, resumable:
- lab
- grep
- browser
- speed ×3: `tools/lab/r3_speed_ab.py --r1 <base>/backend --cur <tree>/backend`
- golden and fin: record against the base tag, compare, plus a base-vs-base control
- isolation proof: `tools/isolation_proof.py`
- suites in both modes: `tools/lab/r2_shards.sh sa|rs`
- live-like boot: `tools/lab/bk2_boot.py --src kkt_r5_src --base-tree <base worktree>`

`bk2_boot.py` reports `PASS: false` when writes go beyond the plain restart. Root asked to give it a per-pocket list of expected writes so that it reports PASS.

**Scratch server:**
- Start one with `bash /root/bk2_srv.sh <tree> <db> <port>`. It uses the rate-limit bypass token `kkt-test-bypass-local`.
- Start the replica set with `/root/bk2_rs.sh`.

**Owner-app device access in labs:** `tools/lab/oa1_lab.py` does three things:
- it gives KKT users a B3 PIN login in the lab DB (owner 9000000001, admin 9000000002, accounts 9000000003, partner `projectadmin@kkt.in` 9000000004, PIN 582913);
- it gets the Owner's website session from `tools/mint_test_session.py` and then POST `/api/auth/refresh` with `{"refresh_token": kkt_rt}`;
- it links, approves and polls to get device keys.

Each link request needs a distinct `X-Forwarded-For: "a.b.c.d, 10.0.0.1, 10.0.0.2"`, because the limit is 10 per minute per IP.

**Docs:**
- Edit `backend/tools/owner_app_docs.py`. The contract is built there; each endpoint has `"live": True/False`.
- Run `python -m tools.owner_app_docs --write`, then `--check`.
- `tests/test_oa0_docs.py::test_only_oa1_routes_are_live` compares the live `/owner-app/v1` routes with the contract's live endpoints, plus a fixed set of admin routes. Extend it.

**Code:**
- `routers/owner_app.py`: `device()` checks the key and handles revocation. `owner` and `boss` guard the website routes.
- `services/owner_app.py`: hashes, history rows and the HOME_ONLY permission set.

## Gotchas found the hard way
- **`/var/lib/kkt_lab` is not durable.** A container restart wiped it. /root and Mongo survived.
- **`mongorestore --drop` does not drop collections that are missing from the source.** Drop the target DB first, as `copy()` in `oa1_gate.sh` does.
- **Never edit a gate script while it runs.** Bash reads the file as it goes and will misparse.
- **Expect these static gates to fail on new routes:**
  - `test_format_gate` (ruff format, imports, lines ≤ 160)
  - `test_permission_matrix` (OPEN_EXACT for routes that check keys in code; regenerate by deleting `security/permission_matrix.json`)
  - `test_phase_4` PUBLIC_PREFIXES
  - `test_audit_history` (a mutation handler must call `write_audit` directly or through a helper in the same module)
  - `test_mc0_scope` (`memory/qa/phaseMC0/data_map.json`: routes and collections)
  - `test_index_snapshot` (`python -m tools.index_snapshot --write`)
  - `test_openapi` (`python -m tools.openapi_snapshot --write`)
  - `test_no_hardcoded_credentials` (labs read `TEST_PASSWORD` from env)
  - `test_mc2_company` (home-only permissions)
- **Known flake:** `test_connection_matrix_all_green` under load. A rerun passes.
- **Finish pre-check lint:** `frontend/public/review/reports-plan/app.js` failed it on /app. It is fixed on the oa1 branch as f95a751.
