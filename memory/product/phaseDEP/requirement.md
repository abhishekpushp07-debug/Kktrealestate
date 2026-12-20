# Phase DEP: fix the old library security warnings (server + website), safely

- Version: phase-dep0 / dep1 / dep2 → gated release **12.2.5**. Builder: web_app_dev. Owner (2026-12-20) chose this pocket and gave full authority. Main = 12.2.4 (live since 2026-12-20 07:18 UTC) and stays frozen until a gated release + my MERGE GO.
- Known scan (R12b-K item 10, unchanged since 12.0.2): pip-audit = 65 advisories in 10 packages; yarn audit (frontend) = 45 high / 8 critical. These are old, not new. /app/mobile deps are OUT of this phase: they go into the APK and are handled at P31 (the next APK build).

## Pockets (each on its own branch; each is small and leaves the others untouched)
1. **DEP0, triage (read-only).** For every advisory, record:
   - package, installed version, fixed-in version, CVE/GHSA, severity;
   - **reachability**:
     - (R1) loaded by the live backend process;
     - (R2) shipped in the browser bundle;
     - (R3) build/dev-time only (react-scripts, webpack-dev-server, jest, linters);
     - (R4) a test/lab tool only;
     - whether the vulnerable function is actually called (grep the code);
   - the smallest fix: patch → minor → major (a major needs written reasons);
   - the breaking-change risk from the changelog;
   - which tests cover the package.
   Output: memory/qa/phaseDEP/dep0_triage.md (a table) + the proposed group order. **Message the orchestrator with the table summary before DEP1 starts.**
2. **DEP1, backend.** Upgrade in small GROUPS (e.g. the crypto/auth libs together; the HTTP stack; the PDF/Excel libs; the rest).
   - Each group: requirements.txt pinned to exact versions, a clean venv install check, then the full suite sa + rs, the FIN golden + Universal twins (0 diffs), the owner-app contract (owner_app_docs --check), the PDF byte/visual checks where a PDF lib moves, and the bcrypt/passlib sign-in burst (12.2.3) if an auth lib moves.
   - R1 items first; R4 items last or left with a note.
   - A group that breaks anything is reverted and reported, never patched around by weakening a test.
3. **DEP2, frontend.**
   - R2 (bundle) packages first: patch/minor upgrades.
   - For R3 (build-time) advisories inside react-scripts, prefer `resolutions` pins to patched sub-versions, only where the build test + the full UI build pass. Never eject CRA, and never switch the bundler in this phase.
   - Proof: the frontend build test (MEM1 defaults, heap 2048), the bundle size delta, the served-equals-fresh check, the P5/isolation scans and a quick smoke of the key pages (login, Home, bookings, booking detail, a report, Excel/PDF download).
4. **Release 12.2.5** (as 12.2.3/12.2.4):
   - cand branch, version, openapi, full suite sa + rs, money twins, the upgrade/rollback boot check (12.2.4 ↔ 12.2.5), merge_check, a fresh pip-audit + yarn audit (counts before/after);
   - release note + owner deploy note, tag, OB2. MERGE GO from the orchestrator only.

## Rules
- Golden rules: quality first, small pockets, evidence. Never weaken a test or a security rule to get green. Be very sensitive to what is built: no behaviour change, the same figures and the same API contracts.
- No Python or Node runtime version change. No framework major (FastAPI/Starlette/Pydantic/Motor/React/CRA) unless DEP0 proves a reachable critical issue AND the orchestrator approves it in writing.
- Memory/disk guards as always (≤ 2 worktrees, ≥ 2 GB disk free; heavy jobs alone; ≤ 2 private mongods with a 0.5 GB cache).
- KKT preview data read-only. No secrets in git or chat.

## Functional requirements
- REQ-1831 [always] The upgrades shall keep every API response, figure, PDF and Excel output the same as 12.2.4, apart from documented format-only differences.
- REQ-1832 [event] When a dependency group is upgraded, the system shall pass the full suite in sa and rs before the next group starts.
- REQ-1833 [unwanted] If a group breaks a test or changes an output, then the builder shall revert that group and report it.
- REQ-1834 [always] requirements.txt and yarn.lock shall pin exact versions.

## Quality requirements
```
Q-1719  Tag: Vuln.Reachable
        Scale: open advisories of severity high/critical in R1 (backend runtime) + R2 (browser bundle) packages
        Meter: pip-audit + yarn audit + the DEP0 reachability table, on the 12.2.5 SHA
        Must: 0 critical; high only with a written "not reachable / no fix" reason
        Plan: 0 high/critical in R1+R2
Q-1720  Tag: Vuln.Total
        Scale: advisories in total (pip-audit + yarn audit)
        Meter: same
        Must: fewer than 12.2.4 (65 + 53)
        Plan: <= 25 % of 12.2.4
Q-1721  Tag: NoRegression
        Scale: suite failures (sa + rs) + FIN/Universal differences + owner_app_docs mismatches
        Meter: the 12.2.5 gate
        Must: 0
        Plan: 0
Q-1722  Tag: Bundle
        Scale: KB gzip change of the main web bundle
        Meter: build stats
        Must: <= +10
        Plan: <= 0
```
