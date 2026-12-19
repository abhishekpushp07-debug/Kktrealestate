# Journeys: phase SPD1 (speed tail root cause)

- id: JRN-1151
  steps: run the corrected meter with 12.2.2 in two arms (A/A), 5 trials
  expected: the p95 noise per screen is recorded; below 5 points, or the report shows the meter fix that brought it there
- id: JRN-1152
  steps: open the profile results for booking detail and the inventory grid, 12.0.2 vs 12.2.2, under 10 users
  expected: for each screen, the slow-tail time is split into DB wait / Python CPU / lock-transaction wait / event-loop lag / other, with the biggest change named
- id: JRN-1153
  steps: read the bisect table (release tags, then commits)
  expected: each step's p95 on the two screens with the noise band; the first bad commit named, or "no step exceeds the noise"
- id: JRN-1154
  steps: (if a fix is made) run the corrected meter 3 times, the full suite sa + rs, the FIN + Universal twins and merge_check on the release SHA
  expected: p95 within +5 points of 12.0.2 after the noise; 0 suite failures; 0 money differences; FRONTEND == HEAD, SERVED == FRESH
- id: JRN-1155
  steps: (if the cause is a safety change) read the builder's message to the orchestrator
  expected: the trade-off is named with numbers before any code changes; no safety behaviour was weakened
- id: JRN-1156
  steps: start the server in a lab with ACCESS_TOKEN_MINUTES (and every other numeric optional key) set to an empty value
  expected: the server starts; health ok; each key behaves as its documented default (for example, a sign-in token lives the default minutes)
- id: JRN-1157
  steps: start the server in a lab with a numeric key set to a non-number such as "abc"
  expected: the same behaviour as 12.2.2 for that case: no silent new default (interpreted)
