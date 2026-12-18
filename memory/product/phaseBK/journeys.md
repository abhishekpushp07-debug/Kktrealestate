# Phase BK journeys: booking numbers without gaps

- id: JRN-595
  steps: Two staff of one company book the same free flat at the same moment.
  expected: One booking saves with the next number N. The other sees the existing "flat already booked" message. The next booking anyone saves in that company gets N+1, with no hole.

- id: JRN-596
  steps: Five staff try to book the same flat at once, while 20 other bookings on 20 different flats are saved at the same moment.
  expected: 21 bookings save. Their numbers are 21 consecutive numbers with no gap and no duplicate. The contested flat has exactly 1 active booking.

- id: JRN-597
  steps: Start a booking that fails validation (for example a missing required field or a price that does not tie out), then save a valid booking.
  expected: The failed attempt shows its usual message. The valid booking gets the number the failed one would have taken; no hole.

- id: JRN-598
  steps: A booking save is interrupted by a server error after the flat claim (simulated on the scratch copy).
  expected: No booking row, no flat claim and no used-up number remain. The next booking gets the expected next number.

- id: JRN-599
  steps: Two different companies save bookings at the same moment, including a race on one flat in each.
  expected: Each company's numbers continue from its own last number, with no gaps and no duplicates. Neither company sees the other's numbers.

- id: JRN-600
  steps: Open KKT's existing bookings list, a booking's agreement PDF and its demand letter.
  expected: Every existing booking number, including old gaps, is exactly as before. The format and prefix are unchanged.

- id: JRN-601
  steps: Save a receipt against a new booking.
  expected: The receipt number follows the existing receipt series exactly as before.

- id: JRN-602
  steps: Run the full suite with tester-made companies present in the data.
  expected: The demo-story chronology tests check KKT only and pass. No other test changes result.

- id: JRN-603
  steps: Compare KKT's harness, FIN golden and Q-96 checksum against phase-release-6.
  expected: 0 differences.

- id: JRN-604
  steps: Read the written finding on the other number series.
  expected: Each of the other 12 shared number series is listed, with a yes/no on whether a failed save can use up a number, and its code location.
