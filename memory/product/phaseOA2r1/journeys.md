# Phase OA2-r1 journeys

All JRN-649 … JRN-664 (phaseOA2/journeys.md) stay valid and must still pass. None is superseded.

- id: JRN-671
  steps: staff use the website as usual (the website-load script) while 20 linked phones each read the 5 reports at 60 calls a minute; repeat on 1 worker and 2 workers, 3 runs each, with a website-only control between runs
  expected: website p95 rises ≤ +15 % in at least 2 of 3 runs on each worker count, no run above +20 % (Q-252)

- id: JRN-672
  steps: two phones of the same person open FIN-3 with the same filters at the same moment, with nothing cached
  expected: the engine builds it once (build counter = 1); both phones get identical answers with matches_website true

- id: JRN-673
  steps: many phones open different reports cold at the same moment, more than the cold-build cap can take within 5 s
  expected: the extra requests answer 429 `SLOW_DOWN` with a Retry-After header after about 5 s (or at once when the line is full); 0 server errors; the phone retries after Retry-After and gets its answer

- id: JRN-674
  steps: one owner phone at normal pace: open the catalog, open each of the 5 reports, change a filter 3 times
  expected: no 429 at any step; every answer has matches_website true (Q-255a)

- id: JRN-675
  steps: during the JRN-673 overload, staff open Home, Bookings, Receipts and a website report
  expected: every website request answers 2xx, none gets 429 or `SLOW_DOWN`

- id: JRN-676
  steps: the Owner opens FIN-3 Dues & Ageing on the website, then on the phone with the same filters (cold for the app)
  expected: the phone shows the same figures, figure for figure; its cold p95 is ≤ website p95 + 100 ms in 3 of 3 runs on 1 and 2 workers (Q-253)

- id: JRN-677
  steps: on a lab copy, add a receipt that changes a due, then open FIN-3 on the phone
  expected: the phone shows the new due (not the old reused figure); it still equals the website's FIN-3 after the receipt

- id: JRN-678
  steps: Owner presses Settings → Owner app → Report health
  expected: ✓ for all 5 live reports, with times; no error
