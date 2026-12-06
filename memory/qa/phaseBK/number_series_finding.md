# phase-bk: the other 12 shared number series (REQ-1089, JRN-604)

**The question:** can a save that fails, or is refused, use up a number?

**Background:** every `generate_number` / `next_number` call first moves the company's counter (`$inc`) and then inserts the row as a separate write. Any failure between the two leaves a hole.
- **Yes (refusal / race):** a normal refusal (409 / 422) or a lost race after the number is taken burns it. These are the ones to fix next.
- **Yes (server error only):** nothing refuses between the counter step and the insert, so only a crash or a database error in that short window burns a number.
- **No:** the row itself is the allocation (a unique index plus retry), so a failed save never uses a number.

| # | Series | Can a failed save use up a number? | Where the number is taken → where the save can still fail |
|---|---|---|---|
| 1 | Receipt (`receipt_number`) | **No.** The payment insert is the allocation (unique company+series+seq) | `services/receipt_series.py:37` `insert_numbered`, called at `routers/payments.py:555` |
| 2 | Tax invoice (`doc_numbers` series `invoice`) | **No.** The `doc_numbers` row is the allocation, taken after the payment is saved | `services/doc_series.py:41` `allocate`, called at `routers/payments.py:563`, `:442` |
| 3 | P5 receipt (`doc_numbers` series `p5`) | **No.** Same as the tax invoice | `services/doc_series.py:41` |
| 4 | Demand / bill (`demand_number`) | **Yes (race).** Two raises of the same instalment at once: the loser's insert hits the (booking, instalment) unique rule and its number is gone | `services/dues_engine.py:405` → `:435` (`except … duplicate`); bulk path `services/dues_engine.py:459` → `:466` (`BulkWriteError`). Server-error only: `routers/demand_register.py:770` → `:791`, `services/agreement.py:133` → `:154`, `services/ledger.py:463` → `:478` |
| 5 | Credit note (`credit_note_number`) | **Yes (race).** The number is taken before the approve guard; if another person decided the waiver meanwhile, the 409 burns it | `routers/waivers.py:74` (`services/waivers.py:87`) → `routers/waivers.py:87` |
| 6 | Site visit (`visit_number`) | **Yes (refusal).** The visit is inserted with its number and then deleted when the slot turns out full (409 SLOT_FULL) | `routers/visits.py:496` → `:526`; demo / test generator `routers/visits.py:1224` → `:1242` (server error only) |
| 7 | Project code (`project_code`) | **Yes (refusal).** The suggested code's counter moves before the duplicate-code 409 and the reference check 422. It is a code, not a printed money series | `routers/projects.py:256` / `:263` → `:273`, `:274` |
| 8 | Customer code (`customer_code`) | Yes (server error only) | `routers/customers.py:412` → `:417`; lead conversion `routers/leads.py:359` → `:373` |
| 9 | Lead (`lead_number`) | Yes (server error only) | `routers/leads.py:235` → `:244`; `routers/public.py:697` → `:721`; `routers/visits.py:140` → `:165`; `routers/bookings.py:645` (walk-in lead from the booking wizard) |
| 10 | Refund (`refund_number`) | Yes (server error only) | `services/money_ops.py:118` → `:138` (forfeit) and `services/money_ops.py:166` → `:193` |
| 11 | Waiver (`waiver_number`) | Yes (server error only; the 422 checks run before the number) | `routers/waivers.py:140` (`services/waivers.py:83`) → `routers/waivers.py:141` |
| 12 | Service request (`service_request_number`) | Yes (server error only) | `routers/portal.py:1225` → `:1265` |

**Booking** (`booking_number`, the 13th) is fixed in this pocket: `services/booking_series.py`, called at `routers/bookings.py` (`insert_numbered`, last in the unit of work).

## Suggested later pockets (not done here)
- **First, the "Yes (race / refusal)" series: demand, credit note and site visit.**
  - Use the receipt / booking pattern: the insert is the allocation, with a unique index and retry.
  - For credit notes, take the number only after the approve guard succeeds.
  - For visits, check the slot before taking the number.
- **Then the "server error only" series**, the same way, when convenient. Project codes are a suggestion field and need no gap-free rule.
