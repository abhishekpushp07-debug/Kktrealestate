# Journeys: phase ORD

- id: JRN-1242
  steps: run the FIN golden + Universal twins twice on 12.2.7 (two fresh boots)
  expected: 0 value differences and 0 order-only differing lists
- id: JRN-1243
  steps: compare FIN golden + Universal 12.2.6 vs 12.2.7
  expected: 0 value differences; any order difference only among rows with equal sort keys (listed)
- id: JRN-1244
  steps: open the FIN-2 drill and download its xlsx twice
  expected: identical row order both times, on the website and in the owner app
- id: JRN-1245
  steps: send 20 refused report calls (e.g. a 120-day CASH-DAY range) and read backend.err.log
  expected: each answers 422 BAD_FILTER as in 12.2.6; no "Future exception was never retrieved" line
