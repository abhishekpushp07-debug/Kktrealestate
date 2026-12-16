# Iteration 11 — AP-W1-r1
- src/files.ts (native: expo-file-system File.downloadFileAsync into Paths.cache/files/<savedAt>-<endsAt>/name, expo-sharing shareAsync; purgeFiles(all), startFileJanitor on session mount + AppState active) / src/files.web.ts (browser path).
- session.tsx: purgeFiles(true) in wipeAll, LOCKED reaction and lock-state locked; NOT on background cover.
- Errors: qa/apw1/reachable_codes.py (AST call graph, read-only) → 85 codes; gen_error_map.py fails if any lacks hand text. textFor: hand text or "That did not go through." + server message.
- Harness: src/lab/LabWrite.tsx, app/lab-write.tsx requires it under __DEV__ (expo-router ctx includes .web files on native, so platform files don't exclude). Proof qa/apw1/lab_exclusion.txt via Metro entry.bundle?dev=false.
- expo-file-system pinned ~58.0.17 to match expo's nested copy (dedupe).
- Pending AP-W1-r2: book resend/replay + GET /books + Content-Disposition once OABK-I1 lands.
