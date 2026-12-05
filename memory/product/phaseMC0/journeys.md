# Phase MC0: Journeys (acceptance criteria)

The golden-rule proof: the harness vs phase-release-4 shows 0 differences, FIN golden 0, Q-96 identical, the suites pass with only the historic F5, CI is clean, served == fresh. Nothing in the app behaves differently.

- **JRN-537 The map is complete**
  - steps: Compare the map's collection list with the database's collection list, the map's routes with the route registry, and the map's jobs with the scheduler's job list.
  - expected: Nothing is missing from the map (Q-188 = 0).
- **JRN-538 Every business query is classified**
  - steps: Run the scope check test.
  - expected:
    - It lists every unscoped business query with file:line.
    - The count matches the map.
    - The suite still passes, because the check is report-only in MC0.
- **JRN-539 Caches and counters**
  - steps: Read the cache and counter sections of the map.
  - expected: Every cache key and number series shows whether it includes the company, and those that don't are rated with their MC1 fix.
- **JRN-540 High risks first**
  - steps: Open data_map.md.
  - expected: A plain-language summary, with High risks on top (places where one company could see another's data), each with its fix.
- **JRN-541 Wording list**
  - steps: Read the wording section.
  - expected: Every KKT-specific word (P5, Counter, KKT name…) is listed with where it appears.
- **JRN-542 Nothing changed**
  - steps: Use the app as Owner, an Account-only user and a staff PIN user; run the harness.
  - expected: Same screens, same numbers, same access as release-4; harness 0 differences.
- **JRN-543 Old secrets folder gone**
  - steps: Check for /app/.pre3g and run the build.
  - expected: The folder is gone, nothing referenced it, and the build is identical.
