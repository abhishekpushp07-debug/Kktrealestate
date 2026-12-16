# AP-PY test data (preview KKT)

The only booking used for real payments is **BK-2627-3377**, id `cca79a37-4c35-41af-a6bc-f5010577fceb`.
It is the Active test booking "ZZ App Test 3", flat C-1403.
Limits: at most 3 real payments and at most 2 cheques (one cleared, one bounced). No reverse on real data.

| # | Receipt | Mode | Amount | Date stored | How it was made | Final state |
|---|---|---|---|---|---|---|
| 1 | KKT/9899/00001 (id `09e00a1b-ea22-483c-8b45-7730673c184e`) | Cheque ZZ-422 | ₹1,000 | **2099-01-01** | **Unplanned** (see below) | Pending → bounced (planned) |

**Payment 1 was not planned.**
- The test meant to use the 422 method: the in-flight body was changed to `payment_date: 2099-01-01`, expecting
  "payment_date cannot be in the future" (422).
- The server **accepted** it. `PaymentIn._rules` returns early for `allocation: "auto"`, so the future-date check
  only runs for manual allocation. That is a server finding, reported to the root.
- The app's own form allows only dates from the booking date up to today. The bad date came only from the test's
  rewrite of the request.
- This payment counts as real payment 1 and cheque 1 of the limits. It will be the **bounced** cheque, so it moves
  no money.
