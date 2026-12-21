# Journeys: phase TIE

- id: JRN-1236
  steps: run tools/tieout.py on a fresh preview copy with 12.2.6
  expected: all rows PASS, or each exception listed with its written reason; the 2 activity live-log rows explained and fixed at their true cause
- id: JRN-1237
  steps: on a fixture where Cheque/NEFT/RTGS and Cash have exactly equal shares, open FIN-2 on the website and in the owner app, 20 times with different query plans
  expected: the same "brought the most" mode every time, picked by the stable tie rule; all figures unchanged
- id: JRN-1238
  steps: compare FIN golden (396) and Universal (23) between 12.2.5 and 12.2.6
  expected: 0 differences, apart from the declared TIE2 sentence on tie data
- id: JRN-1239
  steps: sign in, collapse the sidebar, Day and Night
  expected: a legible ruby KKT mark (at least 40 px wide) in the rail; the expanded sidebar and login logo unchanged
- id: JRN-1240
  steps: on /login (signed out), switch Day ↔ Night, reload
  expected: no "Theme not saved" toast; the chosen theme is kept after reload
- id: JRN-1241
  steps: signed in, switch the theme
  expected: saved to the account exactly as in 12.2.5
