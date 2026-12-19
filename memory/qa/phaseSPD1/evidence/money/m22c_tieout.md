# Report tie-outs · DB `kkt_fingold_spd1_m22c` · 2026-12-19

| Tie-out | Report value | Raw value | Result | Note |
|---|---|---|---|---|
| collections FY total == Σ cleared receipts | `38391842200` | `38391842200` | **PASS** |  |
| cheques-in-hand count == Pending payments | `1` | `1` | **PASS** |  |
| cheques-in-hand amount == Σ Pending | `4000000` | `4000000` | **PASS** |  |
| cheque register rows == instrument payments | `136` | `136` | **PASS** | raw by status {'Bounced': 3, 'Cleared': 132, 'Pending': 1} |
| inventory report by_status == flats | `{'Available': 147, 'Booked': 87, 'Sold': 1, 'Blocked': 2, 'Not for sal` | `{'Available': 147, 'Booked': 87, 'Blocked': 2, 'Not for sale': 1, 'Sol` | **PASS** |  |
| home units/available tiles == flats | `(238, 147)` | `(238, 147)` | **PASS** |  |
| legacy dashboard inventory == flats | `{'Available': 147, 'Booked': 87, 'Sold': 1, 'Blocked': 2, 'Not for sal` | `{'Available': 147, 'Booked': 87, 'Blocked': 2, 'Not for sale': 1, 'Sol` | **PASS** |  |
| outstanding total == Σ booking summary dues | `15719069900` | `15719069900` | **PASS** |  |
| home overdue tile == Σ bookings overdue (definitions.ageing_bands) | `13060766900` | `13060766900` | **PASS** |  |
| report overdue == Σ bookings overdue | `13060766900` | `13060766900` | **PASS** |  |
| dashboard overdue == report overdue | `13060766900` | `13060766900` | **PASS** |  |
| Outstanding by customer: one row per customer id | `82` | `82` | **PASS** |  |
| Outstanding by customer Σ net balance == by booking Σ net balance | `15595630700` | `15595630700` | **PASS** |  |
| Outstanding & Ageing band Not due == Σ bookings band Not due (definitions.ageing_bands) | `2658303000` | `2658303000` | **PASS** |  |
| Outstanding & Ageing band 0-30 == Σ bookings band 0-30 (definitions.ageing_bands) | `10539741700` | `10539741700` | **PASS** |  |
| Outstanding & Ageing band 31-60 == Σ bookings band 31-60 (definitions.ageing_bands) | `556309600` | `556309600` | **PASS** |  |
| Outstanding & Ageing band 61-90 == Σ bookings band 61-90 (definitions.ageing_bands) | `358517200` | `358517200` | **PASS** |  |
| Outstanding & Ageing band 90+ == Σ bookings band 90+ (definitions.ageing_bands) | `1606198400` | `1606198400` | **PASS** |  |
| booking card overdue days == definitions.overdue_days (every live booking) | `88` | `88` | **PASS** |  |
| other-charge parts with bill_day <= due_on | `774` | `774` | **PASS** |  |
| GST-with-stage part bill_day == the day of the instalment bill it was billed with | `771` | `771` | **PASS** |  |
| other-charge part due_on == its bill's due, else bill_day + days-to-pay | `774` | `774` | **PASS** |  |
| ageing bands sum == report total outstanding | `15719069900` | `15719069900` | **PASS** |  |
| report bands == Σ booking bands | `{'Not due': 2658303000, '0-30': 10539741700, '31-60': 556309600, '61-9` | `{'Not due': 2658303000, '0-30': 10539741700, '31-60': 556309600, '61-9` | **PASS** |  |
| home outstanding tile == Σ booking dues | `15719069900` | `15719069900` | **PASS** |  |
| home outstanding tile == outstanding report due | `15719069900` | `15719069900` | **PASS** |  |
| ONE NUMBER: Home outstanding == Outstanding report total | `15719069900` | `15719069900` | **PASS** |  |
| ONE NUMBER: Outstanding report total == Σ booking.summary.outstanding_paise | `15719069900` | `15719069900` | **PASS** |  |
| Home advance held == Σ booking.summary.advance_paise | `123439200` | `123439200` | **PASS** |  |
| refunds API Paid total == Σ paid refunds | `46781700` | `46781700` | **PASS** |  |
| cancellations report refund paid == Σ paid refunds | `46781700` | `46781700` | **PASS** |  |
| ledger REFUND contra rows == Σ paid refunds (all buckets) | `46781700` | `46781700` | **PASS** |  |
| bounce charges on bookings == bounce-charge audit rows | `3` | `3` | **PASS** |  |
| transferred bookings' flats point back to booking | `5` | `5` | **PASS** |  |
| cancelled bookings carry no open demands | `0` | `0` | **PASS** |  |
| demand-vs-collection (default: live bookings) + Cancelled bookings line == Σ non-void demands | `55608292600` | `55608292600` | **PASS** |  |
| legacy dashboard collections.month == Σ cleared this month | `300000` | `300000` | **PASS** | month=2026-12 |
| cancellations rows == Cancelled bookings | `7` | `7` | **PASS** |  |
| sales-leads total == leads | `156` | `156` | **PASS** |  |
| Σ cleared cash receipts == booking.summary.cash_paid (all active) | `0` | `0` | **PASS** | count of bookings that differ |
| Σ Udhar − Σ Jama == outstanding − advance (every booking) | `0` | `0` | **PASS** | two-sided ledger law |
| manual bills counted in Outstanding (order = plan % + Σ manual) | `0` | `0` | **PASS** | 3 with manual bills |
| Σ customer-card Due == Σ live booking outstanding | `15719069900` | `15719069900` | **PASS** |  |
| Σ customer-card Advance == Σ live booking advance | `123439200` | `123439200` | **PASS** |  |
| Σ customer-card Overdue == ageing report overdue (definitions.ageing_for_bookings, incl. other charges) | `13060766900` | `13060766900` | **PASS** |  |
| customer segments partition All (overdue + on track + all clear + advance-only + no booking) | `91` | `91` | **PASS** |  |
| Advance chip == customers holding an advance (raw bookings) | `8` | `8` | **PASS** |  |
| KYC pending chip == active customers not Verified (raw) | `11` | `11` | **PASS** |  |
| customer-card 'agreement pending' == customers with an unsigned live booking (raw) | `0` | `0` | **PASS** |  |
| GGV banner 'booked or sold' == tower chart == raw flats | `(12, 12)` | `(12, 12)` | **PASS** |  |
| SGH banner 'booked or sold' == tower chart == raw flats | `(76, 76)` | `(76, 76)` | **PASS** |  |
| 2022-01 banner 'booked or sold' == tower chart == raw flats | `(0, 0)` | `(0, 0)` | **PASS** |  |
| YE banner 'booked or sold' == tower chart == raw flats | `(0, 0)` | `(0, 0)` | **PASS** |  |
| TSA6 banner 'booked or sold' == tower chart == raw flats | `(0, 0)` | `(0, 0)` | **PASS** |  |
| Σ project-card Collected == Σ live booking Jama − waived | `37954369100` | `37954369100` | **PASS** |  |
| Σ project-card Outstanding == Σ live booking outstanding | `15719069900` | `15719069900` | **PASS** |  |
| booking-card Due == booking outstanding, one plan segment per instalment | `0` | `0` | **PASS** | 87 active bookings |
| plan-timeline row states == booking-card plan segments | `0` | `0` | **PASS** | 25 bookings |
| /bookings segment counts sum == list total | `95` | `95` | **PASS** |  |
| /projects segment counts sum == list total | `5` | `5` | **PASS** |  |
| Home month Cash·Account·Other == Σ allocation parts | `{'Cash': 0, 'Account': 0, 'Other': 300000}` | `{'Cash': 0, 'Account': 0, 'Other': 300000}` | **PASS** |  |
| Home month total == Cash + Account + Other | `300000` | `300000` | **PASS** |  |
| trends current month split == Σ allocation parts | `{'Cash': 0, 'Account': 0, 'Other': 300000}` | `{'Cash': 0, 'Account': 0, 'Other': 300000}` | **PASS** |  |
| collections-v2 (this month, by bucket) == Σ allocation parts | `{'Cash': 0, 'Account': 0, 'Other': 300000}` | `{'Cash': 0, 'Account': 0, 'Other': 300000}` | **PASS** |  |
| collections FY cash/account/other == Σ allocation parts | `{'Cash': 17409378100, 'Account': 20469734000, 'Other': 512730100}` | `{'Cash': 17409378100, 'Account': 20469734000, 'Other': 512730100}` | **PASS** |  |
| carried: opening + billed in period − received − waived in period == closing | `15595630700` | `15595630700` | **PASS** |  |
| bridge: received by payment date == Collections net received (receipt basis) | `21644727500` | `21644727500` | **PASS** |  |
| bridge: by payment date − not live − dated in, cleared after + dated before, cleared in + refunds == carried received | `21488797400` | `21488797400` | **PASS** |  |
| bridge from 2025-04-01: by clearance == carried received | `37954369100` | `37954369100` | **PASS** |  |
| bridge from 2026-12-03: by clearance == carried received | `0` | `0` | **PASS** |  |
| carried: closing == Outstanding report net balance (today) | `15595630700` | `15595630700` | **PASS** |  |
| formula: Bills vs Collection cash + account billed == total billed | `52794350600` | `52794350600` | **PASS** |  |
| bridge: Bills vs Collection (live) + other charges billed == Outstanding bill raised | `53554557300` | `53554557300` | **PASS** |  |
| formula: Advances cash + account + other charges == total advance | `123439200` | `123439200` | **PASS** |  |
| credit notes: every amount and GST credit in whole rupees | `[]` | `[]` | **PASS** |  |
| formula: Advances total == Outstanding report advance held | `123439200` | `123439200` | **PASS** |  |
| formula: Cheques cleared + bounced + pending == register amount | `4700523400` | `4700523400` | **PASS** |  |
| formula: Bank-wise sum of banks == total | `10008895600` | `10008895600` | **PASS** |  |
| formula: Bank-wise cleared + reversed == received | `10008895600` | `10008895600` | **PASS** |  |
| identity: Bank-wise + Cash == Collections (this FY) | `21644727500` | `21644727500` | **PASS** |  |
| Home due ageing == Outstanding report ageing (per band) | `{'Not due': 2658303000, '0-30': 10539741700, '31-60': 556309600, '61-9` | `{'Not due': 2658303000, '0-30': 10539741700, '31-60': 556309600, '61-9` | **PASS** |  |
| Home due ageing total == report Outstanding | `15719069900` | `15719069900` | **PASS** |  |
| Home ageing (today) loads | `True` | `True` | **PASS** |  |
| Home ageing (today) /reports/outstanding-v2 ageing[bucket=Not due].amount_paise | `2658303000` | `2658303000` | **PASS** | {} |
| Home ageing (today) /reports/outstanding-v2 ageing[bucket=0-30].amount_paise | `10539741700` | `10539741700` | **PASS** | {} |
| Home ageing (today) /reports/outstanding-v2 ageing[bucket=31-60].amount_paise | `556309600` | `556309600` | **PASS** | {} |
| Home ageing (today) /reports/outstanding-v2 ageing[bucket=61-90].amount_paise | `358517200` | `358517200` | **PASS** | {} |
| Home ageing (today) /reports/outstanding-v2 ageing[bucket=90+].amount_paise | `1606198400` | `1606198400` | **PASS** | {} |
| Home ageing (today) /reports/outstanding-v2 totals.outstanding_paise | `15719069900` | `15719069900` | **PASS** | {} |
| Home money_today (today) loads | `True` | `True` | **PASS** |  |
| Home money_today (today) /reports/collections-v2 totals.cash_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (today) /reports/collections-v2 totals.account_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (today) /reports/collections-v2 totals.other_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (today) /reports/collections-v2 totals.total_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (today) /payments/summary Pending.amount_paise | `4000000` | `4000000` | **PASS** | {'status': 'Pending'} |
| Home due_vs_received (today) loads | `True` | `True` | **PASS** |  |
| Home due_vs_received (today) /demands/register totals.total_paise | `0` | `0` | **PASS** | {'basis': 'due', 'date_from': '2026-12-19', 'date_to': '2026 |
| Home due_vs_received (today) /reports/collections-v2 totals.total_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home call_today (today) loads | `True` | `True` | **PASS** |  |
| Home call_today (today) /leads total | `15` | `15` | **PASS** | {'due_today': True} |
| Home call_today (today) /site-visits total | `0` | `0` | **PASS** | {'date_from': '2026-12-19', 'date_to': '2026-12-19', 'status |
| Home inflow_30 (today) loads | `True` | `True` | **PASS** |  |
| Home inflow_30 (today) /demands/register totals.balance_paise | `2556725000` | `2556725000` | **PASS** | {'basis': 'due', 'date_from': '2026-12-20', 'date_to': '2027 |
| Home inflow_30 (today) /payments/summary Pending.amount_paise | `4000000` | `4000000` | **PASS** | {'status': 'Pending'} |
| Home next_milestone (today) loads | `True` | `True` | **PASS** |  |
| Home next_milestone (today) /blocks/fcda7066-1e1b-4c97-9a92-f929f55409d1/stages/ba6ca590-d909-4985-b032-d055d5ddde0d/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (today) /blocks/19ba7fa1-03f6-4b4a-b594-20d7afc35e2f/stages/2e42f64a-ba38-4454-aebe-ddae10fab70a/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (today) /blocks/5d2087ec-b20a-4abb-ae11-3a1bf447f158/stages/d60cd0cf-dcdc-4e09-a375-977838cbb1a4/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (today) /blocks/cabe48b7-d5fe-40ed-ae75-0ab01d693877/stages/ab5fb388-ca9f-46b0-b260-060d213c1b34/preview total_paise | `1494081900` | `1494081900` | **PASS** | {} |
| Home next_milestone (today) /blocks/0d220380-bdd3-4202-9769-7a5db753b75a/stages/892b47c6-35c7-42e2-bbca-5734bd291f76/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (today) /blocks/432fda0a-fea4-484f-a5f6-a6cb1209ceb4/stages/6f511590-e9a7-48a0-a6a4-909e8c2237aa/preview total_paise | `0` | `0` | **PASS** | {} |
| Home inventory (today) loads | `True` | `True` | **PASS** |  |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (today) /flats total | `48` | `48` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (today) /flats total | `48` | `48` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (today) /flats total | `12` | `12` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (today) /flats total | `20` | `20` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (today) /flats total | `14` | `14` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (today) /flats total | `15` | `15` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (today) /flats total | `2` | `2` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (today) /flats total | `15` | `15` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (today) /flats total | `41` | `41` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (today) /flats total | `6` | `6` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (today) /flats total | `11` | `11` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (today) /flats total | `1` | `1` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (today) /flats total | `4` | `4` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (today) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home flat_status (today) loads | `True` | `True` | **PASS** |  |
| Home construction (today) loads | `True` | `True` | **PASS** |  |
| Home pipeline (today) loads | `True` | `True` | **PASS** |  |
| Home pipeline (today) /leads total | `0` | `0` | **PASS** | {'created_from': '2026-12-19', 'created_to': '2026-12-19'} |
| Home pipeline (today) /site-visits total | `0` | `0` | **PASS** | {'date_from': '2026-12-19', 'date_to': '2026-12-19', 'status |
| Home pipeline (today) /bookings total | `0` | `0` | **PASS** | {'date_from': '2026-12-19', 'date_to': '2026-12-19', 'status |
| Home pipeline (today) /leads total | `0` | `0` | **PASS** | {'created_from': '2026-12-19', 'created_to': '2026-12-19', ' |
| Home attention (today) loads | `True` | `True` | **PASS** |  |
| Home attention (today) /flats total | `0` | `0` | **PASS** | {'hold_expiring': True} |
| Home attention (today) /payments/summary Bounced.count | `1` | `1` | **PASS** | {'status': 'Bounced', 'unreplaced': True} |
| Home attention (today) /demands/register totals.count | `5` | `5` | **PASS** | {'stale_days': 30} |
| Home ageing (month) loads | `True` | `True` | **PASS** |  |
| Home ageing (month) /reports/outstanding-v2 ageing[bucket=Not due].amount_paise | `2658303000` | `2658303000` | **PASS** | {} |
| Home ageing (month) /reports/outstanding-v2 ageing[bucket=0-30].amount_paise | `10539741700` | `10539741700` | **PASS** | {} |
| Home ageing (month) /reports/outstanding-v2 ageing[bucket=31-60].amount_paise | `556309600` | `556309600` | **PASS** | {} |
| Home ageing (month) /reports/outstanding-v2 ageing[bucket=61-90].amount_paise | `358517200` | `358517200` | **PASS** | {} |
| Home ageing (month) /reports/outstanding-v2 ageing[bucket=90+].amount_paise | `1606198400` | `1606198400` | **PASS** | {} |
| Home ageing (month) /reports/outstanding-v2 totals.outstanding_paise | `15719069900` | `15719069900` | **PASS** | {} |
| Home money_today (month) loads | `True` | `True` | **PASS** |  |
| Home money_today (month) /reports/collections-v2 totals.cash_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (month) /reports/collections-v2 totals.account_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (month) /reports/collections-v2 totals.other_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (month) /reports/collections-v2 totals.total_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (month) /payments/summary Pending.amount_paise | `4000000` | `4000000` | **PASS** | {'status': 'Pending'} |
| Home due_vs_received (month) loads | `True` | `True` | **PASS** |  |
| Home due_vs_received (month) /demands/register totals.total_paise | `11188399000` | `11188399000` | **PASS** | {'basis': 'due', 'date_from': '2026-12-01', 'date_to': '2026 |
| Home due_vs_received (month) /reports/collections-v2 totals.total_paise | `300000` | `300000` | **PASS** | {'from_date': '2026-12-01', 'to_date': '2026-12-31'} |
| Home call_today (month) loads | `True` | `True` | **PASS** |  |
| Home call_today (month) /leads total | `15` | `15` | **PASS** | {'due_today': True} |
| Home call_today (month) /site-visits total | `0` | `0` | **PASS** | {'date_from': '2026-12-19', 'date_to': '2026-12-19', 'status |
| Home inflow_30 (month) loads | `True` | `True` | **PASS** |  |
| Home inflow_30 (month) /demands/register totals.balance_paise | `2556725000` | `2556725000` | **PASS** | {'basis': 'due', 'date_from': '2026-12-20', 'date_to': '2027 |
| Home inflow_30 (month) /payments/summary Pending.amount_paise | `4000000` | `4000000` | **PASS** | {'status': 'Pending'} |
| Home next_milestone (month) loads | `True` | `True` | **PASS** |  |
| Home next_milestone (month) /blocks/fcda7066-1e1b-4c97-9a92-f929f55409d1/stages/ba6ca590-d909-4985-b032-d055d5ddde0d/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (month) /blocks/19ba7fa1-03f6-4b4a-b594-20d7afc35e2f/stages/2e42f64a-ba38-4454-aebe-ddae10fab70a/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (month) /blocks/5d2087ec-b20a-4abb-ae11-3a1bf447f158/stages/d60cd0cf-dcdc-4e09-a375-977838cbb1a4/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (month) /blocks/cabe48b7-d5fe-40ed-ae75-0ab01d693877/stages/ab5fb388-ca9f-46b0-b260-060d213c1b34/preview total_paise | `1494081900` | `1494081900` | **PASS** | {} |
| Home next_milestone (month) /blocks/0d220380-bdd3-4202-9769-7a5db753b75a/stages/892b47c6-35c7-42e2-bbca-5734bd291f76/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (month) /blocks/432fda0a-fea4-484f-a5f6-a6cb1209ceb4/stages/6f511590-e9a7-48a0-a6a4-909e8c2237aa/preview total_paise | `0` | `0` | **PASS** | {} |
| Home inventory (month) loads | `True` | `True` | **PASS** |  |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (month) /flats total | `48` | `48` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (month) /flats total | `48` | `48` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (month) /flats total | `12` | `12` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (month) /flats total | `20` | `20` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (month) /flats total | `14` | `14` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (month) /flats total | `15` | `15` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (month) /flats total | `2` | `2` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (month) /flats total | `15` | `15` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (month) /flats total | `41` | `41` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (month) /flats total | `6` | `6` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (month) /flats total | `11` | `11` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (month) /flats total | `1` | `1` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (month) /flats total | `4` | `4` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (month) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home flat_status (month) loads | `True` | `True` | **PASS** |  |
| Home construction (month) loads | `True` | `True` | **PASS** |  |
| Home pipeline (month) loads | `True` | `True` | **PASS** |  |
| Home pipeline (month) /leads total | `9` | `9` | **PASS** | {'created_from': '2026-12-01', 'created_to': '2026-12-31'} |
| Home pipeline (month) /site-visits total | `0` | `0` | **PASS** | {'date_from': '2026-12-01', 'date_to': '2026-12-31', 'status |
| Home pipeline (month) /bookings total | `3` | `3` | **PASS** | {'date_from': '2026-12-01', 'date_to': '2026-12-31', 'status |
| Home pipeline (month) /leads total | `4` | `4` | **PASS** | {'created_from': '2026-12-01', 'created_to': '2026-12-31', ' |
| Home attention (month) loads | `True` | `True` | **PASS** |  |
| Home attention (month) /flats total | `0` | `0` | **PASS** | {'hold_expiring': True} |
| Home attention (month) /payments/summary Bounced.count | `1` | `1` | **PASS** | {'status': 'Bounced', 'unreplaced': True} |
| Home attention (month) /demands/register totals.count | `5` | `5` | **PASS** | {'stale_days': 30} |
| Home ageing (fy) loads | `True` | `True` | **PASS** |  |
| Home ageing (fy) /reports/outstanding-v2 ageing[bucket=Not due].amount_paise | `2658303000` | `2658303000` | **PASS** | {} |
| Home ageing (fy) /reports/outstanding-v2 ageing[bucket=0-30].amount_paise | `10539741700` | `10539741700` | **PASS** | {} |
| Home ageing (fy) /reports/outstanding-v2 ageing[bucket=31-60].amount_paise | `556309600` | `556309600` | **PASS** | {} |
| Home ageing (fy) /reports/outstanding-v2 ageing[bucket=61-90].amount_paise | `358517200` | `358517200` | **PASS** | {} |
| Home ageing (fy) /reports/outstanding-v2 ageing[bucket=90+].amount_paise | `1606198400` | `1606198400` | **PASS** | {} |
| Home ageing (fy) /reports/outstanding-v2 totals.outstanding_paise | `15719069900` | `15719069900` | **PASS** | {} |
| Home money_today (fy) loads | `True` | `True` | **PASS** |  |
| Home money_today (fy) /reports/collections-v2 totals.cash_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (fy) /reports/collections-v2 totals.account_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (fy) /reports/collections-v2 totals.other_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (fy) /reports/collections-v2 totals.total_paise | `0` | `0` | **PASS** | {'from_date': '2026-12-19', 'to_date': '2026-12-19'} |
| Home money_today (fy) /payments/summary Pending.amount_paise | `4000000` | `4000000` | **PASS** | {'status': 'Pending'} |
| Home due_vs_received (fy) loads | `True` | `True` | **PASS** |  |
| Home due_vs_received (fy) /demands/register totals.total_paise | `35222967600` | `35222967600` | **PASS** | {'basis': 'due', 'date_from': '2026-04-01', 'date_to': '2027 |
| Home due_vs_received (fy) /reports/collections-v2 totals.total_paise | `21644727500` | `21644727500` | **PASS** | {'from_date': '2026-04-01', 'to_date': '2027-03-31'} |
| Home call_today (fy) loads | `True` | `True` | **PASS** |  |
| Home call_today (fy) /leads total | `15` | `15` | **PASS** | {'due_today': True} |
| Home call_today (fy) /site-visits total | `0` | `0` | **PASS** | {'date_from': '2026-12-19', 'date_to': '2026-12-19', 'status |
| Home inflow_30 (fy) loads | `True` | `True` | **PASS** |  |
| Home inflow_30 (fy) /demands/register totals.balance_paise | `2556725000` | `2556725000` | **PASS** | {'basis': 'due', 'date_from': '2026-12-20', 'date_to': '2027 |
| Home inflow_30 (fy) /payments/summary Pending.amount_paise | `4000000` | `4000000` | **PASS** | {'status': 'Pending'} |
| Home next_milestone (fy) loads | `True` | `True` | **PASS** |  |
| Home next_milestone (fy) /blocks/fcda7066-1e1b-4c97-9a92-f929f55409d1/stages/ba6ca590-d909-4985-b032-d055d5ddde0d/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (fy) /blocks/19ba7fa1-03f6-4b4a-b594-20d7afc35e2f/stages/2e42f64a-ba38-4454-aebe-ddae10fab70a/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (fy) /blocks/5d2087ec-b20a-4abb-ae11-3a1bf447f158/stages/d60cd0cf-dcdc-4e09-a375-977838cbb1a4/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (fy) /blocks/cabe48b7-d5fe-40ed-ae75-0ab01d693877/stages/ab5fb388-ca9f-46b0-b260-060d213c1b34/preview total_paise | `1494081900` | `1494081900` | **PASS** | {} |
| Home next_milestone (fy) /blocks/0d220380-bdd3-4202-9769-7a5db753b75a/stages/892b47c6-35c7-42e2-bbca-5734bd291f76/preview total_paise | `0` | `0` | **PASS** | {} |
| Home next_milestone (fy) /blocks/432fda0a-fea4-484f-a5f6-a6cb1209ceb4/stages/6f511590-e9a7-48a0-a6a4-909e8c2237aa/preview total_paise | `0` | `0` | **PASS** | {} |
| Home inventory (fy) loads | `True` | `True` | **PASS** |  |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': 'fcda7066-1e1b-4c97-9a92-f929f55409d1', 'status |
| Home inventory (fy) /flats total | `48` | `48` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '8c8d8d49-1575-45d7-86b0-70f09cc71917', 'status |
| Home inventory (fy) /flats total | `48` | `48` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '19ba7fa1-03f6-4b4a-b594-20d7afc35e2f', 'status |
| Home inventory (fy) /flats total | `12` | `12` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (fy) /flats total | `20` | `20` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '5d2087ec-b20a-4abb-ae11-3a1bf447f158', 'status |
| Home inventory (fy) /flats total | `14` | `14` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (fy) /flats total | `15` | `15` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (fy) /flats total | `2` | `2` | **PASS** | {'block_id': 'cabe48b7-d5fe-40ed-ae75-0ab01d693877', 'status |
| Home inventory (fy) /flats total | `15` | `15` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (fy) /flats total | `41` | `41` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '21dca443-0913-4d8f-923f-c23959081b49', 'status |
| Home inventory (fy) /flats total | `6` | `6` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '0d220380-bdd3-4202-9769-7a5db753b75a', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (fy) /flats total | `11` | `11` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (fy) /flats total | `1` | `1` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '439da97b-a56e-4425-adf6-fa4ac195b8f2', 'status |
| Home inventory (fy) /flats total | `4` | `4` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home inventory (fy) /flats total | `0` | `0` | **PASS** | {'block_id': '432fda0a-fea4-484f-a5f6-a6cb1209ceb4', 'status |
| Home flat_status (fy) loads | `True` | `True` | **PASS** |  |
| Home construction (fy) loads | `True` | `True` | **PASS** |  |
| Home pipeline (fy) loads | `True` | `True` | **PASS** |  |
| Home pipeline (fy) /leads total | `84` | `84` | **PASS** | {'created_from': '2026-04-01', 'created_to': '2027-03-31'} |
| Home pipeline (fy) /site-visits total | `26` | `26` | **PASS** | {'date_from': '2026-04-01', 'date_to': '2027-03-31', 'status |
| Home pipeline (fy) /bookings total | `35` | `35` | **PASS** | {'date_from': '2026-04-01', 'date_to': '2027-03-31', 'status |
| Home pipeline (fy) /leads total | `10` | `10` | **PASS** | {'created_from': '2026-04-01', 'created_to': '2027-03-31', ' |
| Home attention (fy) loads | `True` | `True` | **PASS** |  |
| Home attention (fy) /flats total | `0` | `0` | **PASS** | {'hold_expiring': True} |
| Home attention (fy) /payments/summary Bounced.count | `1` | `1` | **PASS** | {'status': 'Bounced', 'unreplaced': True} |
| Home attention (fy) /demands/register totals.count | `5` | `5` | **PASS** | {'stale_days': 30} |
| Home Overdue by age total == report Outstanding (ONE number) | `15719069900` | `15719069900` | **PASS** |  |
| Home Money today == Σ today's allocation parts | `0` | `0` | **PASS** |  |
| report [collections-v2] net Jama (receipt basis, all time) == Σ cleared receipts | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] net Jama == Σ ledger Jama rows (receipts + reversals) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] FY total (cleared basis) == raw payments by cleared date | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] basis label present (cleared) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] FY total (receipt basis) == raw payments by receipt date | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] basis label present (receipt) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] FY total (clearance basis) == raw payments by clearance date | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] basis label present (clearance) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] cleared basis == legacy collections (both: cheque on its clearing day) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] Σ by project == total (total_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] Σ by block == total (total_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] Σ by bucket == total (total_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] Σ by mode == total (total_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] Σ by bank == total (total_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] Σ by rm == total (total_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections-v2] Σ by day == total (total_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] outstanding == Σ definitions.outstanding(summary) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] advance held == Σ definitions.advance | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] net == outstanding − advance == Σ Udhar − Σ Jama (received + waived) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] per booking: report net == ledger net == summary net; report outstanding == summary outstanding | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] outstanding == Home outstanding tile | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] bands Σ == outstanding | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] report bands == Σ definitions.ageing_bands | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] Σ by customer == total (outstanding_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] Σ by customer == total (net_balance_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] Σ by project == total (outstanding_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] Σ by project == total (net_balance_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] Σ by block == total (outstanding_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding-v2] Σ by block == total (net_balance_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [demand-vs-collection] demanded == Σ non-void demands on live bookings + transfer / revision adjustments | `` | `` | **PASS** | tools/tieout_reports.py |
| report [demand-vs-collection] collected == Σ demand.paid (live bookings) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [demand-vs-collection] Include cancelled − default == bridge line Cancelled bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cash-vs-account] cash raised == Σ summary.cash_order_raised | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cash-vs-account] account received == Σ summary.account_paid | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cash-vs-account] cash agreed == Σ booking.cash_agreed | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cash-vs-account] Σ by project == total (cash_balance_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cash-vs-account] Σ by block == total (cash_balance_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cheques] rows == cheque/DD payments | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cheques] amount == Σ instrument amounts | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] Σ forecast + Σ raised == Σ agreement (live bookings) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] per booking: forecast == agreement − raised | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] Σ by project == total (expected_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] Σ by block == total (expected_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] Σ by booking == total (expected_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] Σ by stage == total (expected_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] Σ by month == total (expected_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] default grouping is tower → stage when no planned dates | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] stage grouping: one row per tower·stage, Σ == total | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cancellations] rows == Cancelled bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cancellations] refund paid == Σ paid refunds | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cancellations] ledger REFUND rows == Σ paid refunds | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bank-receipts] cleared == Σ non-cash receipts received (cleared day) in range | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bank-receipts] cheques in hand == Σ receipts in hand at range end | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bank-receipts] Bank-wise + Cash == Collections (one identity, to the paisa) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [other-charges] demanded == Σ other_charges.demanded | `` | `` | **PASS** | tools/tieout_reports.py |
| report [other-charges] collected == Σ other_charges.(paid − waived) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [other-charges] collected == Σ Other ledger Jama (OTHER_CHARGE_PAYMENT + Other reversals/refunds) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [other-charges] Σ by project == total (demanded_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [other-charges] Σ by booking == total (demanded_paise) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [roznamcha-summary] cash received == Σ cleared CASH receipts | `` | `` | **PASS** | tools/tieout_reports.py |
| report [roznamcha-summary] deposits == Σ contra DEPOSIT | `` | `` | **PASS** | tools/tieout_reports.py |
| report [roznamcha-summary] closing == opening + cash in − deposits + withdrawals − cash refunds | `` | `` | **PASS** | tools/tieout_reports.py |
| report [roznamcha-summary] Σ by month == range total (cash in) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [roznamcha-summary] monthly closing == daily closing | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory] units by status == flats | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory] sold value == Σ price of booked/sold flats | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-leads] leads == leads collection | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-leads] converted == Converted leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [site-visits] visits == site_visits | `` | `` | **PASS** | tools/tieout_reports.py |
| report [site-visits] completed == Completed visits | `` | `` | **PASS** | tools/tieout_reports.py |
| report [site-visits] Σ by project == total (scheduled) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [site-visits] Σ by month == total (scheduled) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-team] sold value == Σ live agreement values | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-team] collections == Σ cleared receipts of live bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-team] overdue == outstanding report overdue | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] stage rows == Σ stages of active towers | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] stage demands == Σ ON_STAGE/ON_POSSESSION demands | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] subtotals == Σ their stage rows (demanded) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] no tower name with leading/trailing space | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] GET /payments/demands honours block_id | `` | `` | **PASS** | tools/tieout_reports.py |
| report [service-sla] tickets == service_requests | `` | `` | **PASS** | tools/tieout_reports.py |
| report [activity] audit actions == audit_logs (live log) | `` | `` | **FAIL** | tools/tieout_reports.py |
| report [data-quality] open demands on cancelled bookings == 0 (integrity) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [data-quality] towers without stage plan excludes inactive towers | `` | `` | **PASS** | tools/tieout_reports.py |
| report [data-quality] payment plans not summing 100 == 0 | `` | `` | **PASS** | tools/tieout_reports.py |
| report [data-quality] integrity report ok | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] Σ Account dues + Σ Cash dues == instalment outstanding | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] rows == live bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] Σ bills raised == Σ Cash + Account order raised | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] formula: raised − received − waived + advance == dues | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] final status kind == customer card, every booking | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] overdue days == customer card, every booking | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] ledger share state today == booking summary (as-of path) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] as of 2026-03-31: instalment net dues == ledger rows dated on / before that day | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] as of 2026-03-31 instalment net + other-charge net == carried from before at 2026-04-01 | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] Σ project subtotals == total dues | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] Σ tower subtotals == project subtotal | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-ageing] Σ bands == Σ total due | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-ageing] Σ total due == Σ outstanding (definitions) of live bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-ageing] rows == live bookings with dues | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-ageing] Σ total due == Outstanding & ageing report total | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] formula bridge: total due == Overdue & ageing total due | `` | `` | **PASS** | tools/tieout_reports.py |
| report [advance-holders] Σ advance == Σ booking advance (definitions) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [call-list] Σ due == ageing Σ total due | `` | `` | **PASS** | tools/tieout_reports.py |
| report [call-list] Σ overdue == ageing Σ overdue | `` | `` | **PASS** | tools/tieout_reports.py |
| report [call-list] sorted oldest first | `` | `` | **PASS** | tools/tieout_reports.py |
| report [kyc-pending] agreement pending == live bookings without signed agreement | `` | `` | **PASS** | tools/tieout_reports.py |
| report [payment-behaviour] customers == customers with live bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [payment-behaviour] on time ≤ bills due on every row | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-directory] rows == customers (not deleted) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cancelled-customers] Σ refund payable == Σ cancellation refund | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cancelled-customers] Σ refund paid == Σ refunds paid on cancelled bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-statement] bills − received − waived == Σ last running balance | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-statement] Σ bills == Σ booking Udhar | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections] new sheet == collections-v2 (group_by=month): 7 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections] new sheet == collections-v2 (group_by=receipt): 7 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [day-book] new sheet == roznamcha-summary (group_by=month): 5 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [day-book] new sheet == roznamcha-summary (group_by=day): 5 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bank-receipts] new sheet == bank-receipts: 3 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cheques] new sheet == cheques: 1 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bills-vs-collection] new sheet == demand-vs-collection: 5 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding] new sheet == outstanding-v2 (group_by=project): 7 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding] new sheet == outstanding-v2 (group_by=booking): 7 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cash-vs-account] new sheet == cash-vs-account (group_by=project): 8 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cash-vs-account] new sheet == cash-vs-account (group_by=booking): 8 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [other-charges] new sheet == other-charges (group_by=charge): 4 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [other-charges] new sheet == other-charges (group_by=booking): 4 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] new sheet == receivables-forecast (group_by=stage): 3 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [receivables-forecast] new sheet == receivables-forecast (group_by=booking): 3 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [waivers] new sheet == waiver-register: 2 money totals | `` | `` | **PASS** | tools/tieout_reports.py |
| report [outstanding] filtered by one project == existing report filtered the same way | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections] period 2026-04-01…2026-09-30 == existing report same period | `` | `` | **PASS** | tools/tieout_reports.py |
| report [booking-register] Σ agreement value (Active + Completed) == bookings collection | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-summary] Σ bookings this FY == booking register (not cancelled) this FY | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-summary] Σ agreement value this FY == booking register this FY | `` | `` | **PASS** | tools/tieout_reports.py |
| report [discount-register] Σ discount (all dates) == existing Discount register | `` | `` | **PASS** | tools/tieout_reports.py |
| report [discount-register] Σ discount (all dates) == booking register discount (Active + Completed) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [plan-position] Σ bills raised == Customer status | `` | `` | **PASS** | tools/tieout_reports.py |
| report [plan-position] Σ received == Customer status Account + Cash received | `` | `` | **PASS** | tools/tieout_reports.py |
| report [agreements] signed + pending == live bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [agreements] signed == live bookings with an accepted plan | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cancellations] Σ refund payable == existing Cancellations report | `` | `` | **PASS** | tools/tieout_reports.py |
| report [cancellations] Σ refund paid == existing Cancellations report | `` | `` | **PASS** | tools/tieout_reports.py |
| report [transfers] changes == transfers + revisions + price events on bookings + plan changes in audit log (bookings that exist) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-team] Σ sold (all dates) == existing Sales team report | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-team] Σ bookings (all dates) == existing Sales team report | `` | `` | **PASS** | tools/tieout_reports.py |
| report [realised-rate] Σ agreement value == Plan & stage position | `` | `` | **PASS** | tools/tieout_reports.py |
| report [realised-rate] Σ list − Σ agreement == Σ discount | `` | `` | **PASS** | tools/tieout_reports.py |
| report [booking-health] Σ overdue == Customer status overdue | `` | `` | **PASS** | tools/tieout_reports.py |
| report [booking-health] Σ total due == Customer status total due | `` | `` | **PASS** | tools/tieout_reports.py |
| report [booking-health] healthy + watch + at risk == live bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [project-statement] SGH Σ bill raised == existing Project statement | `` | `` | **PASS** | tools/tieout_reports.py |
| report [project-statement] SGH Σ received == existing Project statement | `` | `` | **PASS** | tools/tieout_reports.py |
| report [project-statement] SGH Σ balance signed == existing Project statement | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Available flats (real layer) == existing Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Hold flats (real layer) == existing Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Blocked flats (real layer) == existing Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Booked flats (real layer) == existing Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Sold flats (real layer) == existing Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Available flats for a display-layer viewer == shown-as available in Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Hold flats for a display-layer viewer == shown-as hold in Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Sold flats for a display-layer viewer == shown-as sold in Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] display-layer viewer sees no Booked / Blocked | `` | `` | **PASS** | tools/tieout_reports.py |
| report [stacking-plan] cells == flats in Inventory status | `` | `` | **PASS** | tools/tieout_reports.py |
| report [price-list] Σ list price of available flats == existing Inventory available value | `` | `` | **PASS** | tools/tieout_reports.py |
| report [price-list] unsold == available + hold in Inventory status | `` | `` | **PASS** | tools/tieout_reports.py |
| report [hold-register] active holds == flats on Hold in the flats master | `` | `` | **PASS** | tools/tieout_reports.py |
| report [hold-register] holds == existing Hold register active holds | `` | `` | **PASS** | tools/tieout_reports.py |
| report [hold-register] lapsing within 48 h == existing Hold register expiring | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Available flats for Sales (display layer) == shown-as available in Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Hold flats for Sales (display layer) == shown-as hold in Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [inventory-status] Sold flats for Sales (display layer) == shown-as sold in Inventory control | `` | `` | **PASS** | tools/tieout_reports.py |
| report [landowner] landowner units == existing Landowner share | `` | `` | **PASS** | tools/tieout_reports.py |
| report [landowner] masked units == existing Masked inventory | `` | `` | **PASS** | tools/tieout_reports.py |
| report [parking] Allotted slots == parking slots master | `` | `` | **PASS** | tools/tieout_reports.py |
| report [parking] Available slots == parking slots master | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] Σ demanded == existing Construction vs plan | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] Σ collected == existing Construction vs plan | `` | `` | **PASS** | tools/tieout_reports.py |
| report [construction-vs-plan] Σ balance == existing Construction vs plan | `` | `` | **PASS** | tools/tieout_reports.py |
| report [stage-bills] Σ bills raised == Customer status | `` | `` | **PASS** | tools/tieout_reports.py |
| report [stage-bills] Σ received == Customer status Account + Cash | `` | `` | **PASS** | tools/tieout_reports.py |
| report [stage-bills] Σ instalment dues == Customer status | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-velocity] Σ unsold == Inventory status available + hold | `` | `` | **PASS** | tools/tieout_reports.py |
| report [sales-velocity] Σ booked in the last 12 months == booking register same window | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] New (this FY) == existing Sales & leads funnel | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] Contacted (this FY) == existing Sales & leads funnel | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] Site Visit Scheduled (this FY) == existing Sales & leads funnel | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] Site Visit Done (this FY) == existing Sales & leads funnel | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] Negotiation (this FY) == existing Sales & leads funnel | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] Converted (this FY) == existing Sales & leads funnel | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] Lost (this FY) == existing Sales & leads funnel | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-funnel] Σ leads (this FY) == existing Sales & leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [source-performance] Website leads / converted == existing Sales & leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [source-performance] Brochure leads / converted == existing Sales & leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [source-performance] Referral leads / converted == existing Sales & leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [source-performance] Walk-in leads / converted == existing Sales & leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [source-performance] Broker leads / converted == existing Sales & leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [source-performance] Campaign leads / converted == existing Sales & leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-register] leads == leads master (live) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [follow-ups] overdue == existing Sales & leads follow-ups overdue (all dates) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [follow-ups] R0 overdue / today / upcoming == raw leads (one definition) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [follow-ups] R0 Home follow-ups due == overdue + today | `` | `` | **PASS** | tools/tieout_reports.py |
| report [visit-register] completed / no-show / cancelled (this FY) == existing Site visit conversion | `` | `` | **PASS** | tools/tieout_reports.py |
| report [visit-register] visits (this FY) == existing scheduled | `` | `` | **PASS** | tools/tieout_reports.py |
| report [visit-register] booked after visit (this FY) == existing converted | `` | `` | **PASS** | tools/tieout_reports.py |
| report [visit-conversion] scheduled / completed / booked == existing Site visit conversion | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lost-leads] lost == leads master status Lost | `` | `` | **PASS** | tools/tieout_reports.py |
| report [response-time] responded + not yet == leads this FY (Lead funnel) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [lead-ageing] open leads == leads master open stages | `` | `` | **PASS** | tools/tieout_reports.py |
| report [team-pipeline] Σ open == Lead ageing open leads | `` | `` | **PASS** | tools/tieout_reports.py |
| report [team-pipeline] Σ follow-ups overdue == Follow-ups overdue | `` | `` | **PASS** | tools/tieout_reports.py |
| report [response-time] average first response (this FY) == existing Sales & leads avg_response_hours | `` | `` | **PASS** | tools/tieout_reports.py |
| report [service-sla] requests / open / resolved == existing Service requests & SLA | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bank-receipts] Collections == Bank-wise + Cash (this FY, to the paisa) | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bank-receipts] identity has no unnamed remainder | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections] identity: bank modes + cash mode == Collections | `` | `` | **PASS** | tools/tieout_reports.py |
| report [collections] cheques in hand line == Bank-wise cheques in hand | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bills-vs-collection] default bill raised == Customer status bills raised | `` | `` | **PASS** | tools/tieout_reports.py |
| report [bills-vs-collection] default view has no cancelled bookings | `` | `` | **PASS** | tools/tieout_reports.py |
| report [customer-status] Customer status bridge line == Bills vs Collection | `` | `` | **PASS** | tools/tieout_reports.py |
| Phase I report tie-outs all PASS | `True` | `False` | **FAIL** | 220 report ties |
| R0 receipt series gap-free (series with a gap) | `0` | `0` | **PASS** |  |
| R0 receipt series duplicates | `0` | `0` | **PASS** |  |
| R0 Σ taxable + CGST + SGST (+ advance) = amount, every invoice | `0` | `0` | **PASS** |  |
| R0 money from all sources = its parts | `38391842200` | `38391842200` | **PASS** |  |
| R0 money from all sources = raw cleared receipts + disbursements | `38391842200` | `38391842200` | **PASS** |  |
| 3J v2 law [split] holds on every new-model booking | `0` | `0` | **PASS** | 95 bookings |
| 3J v2 law [agreement] holds on every new-model booking | `0` | `0` | **PASS** | 95 bookings |
| 3J v2 law [deal] holds on every new-model booking | `0` | `0` | **PASS** | 95 bookings |
| 3J v2 law [gst] holds on every new-model booking | `0` | `0` | **PASS** | 95 bookings |
| 3J v2 law [ledger_total] holds on every new-model booking | `0` | `0` | **PASS** | 95 bookings |
| 3J v2 law [p5_bucket] holds on every new-model booking | `0` | `0` | **PASS** | 95 bookings |
| 3J v2 law [gst_line] holds on every new-model booking | `0` | `0` | **PASS** | 95 bookings |
| 3J law: Σ P5-mode receipts allocated to Account / GST lines = 0 | `0` | `0` | **PASS** | paise |
| 3O law: Account above Cap before agreement only once P5 fully billed | `0` | `0` | **PASS** | 9 P5-first bookings |
| 3O law: P5 billed + Account billed ≤ s × D before agreement | `0` | `0` | **PASS** | 1 with 'Ask for full P5' skipped |
| 3A law: both shares reach 100 % at the last stage | `0` | `0` | **PASS** | agreed bookings at 100 % |
| 3A law: no agreement Signed with P5 left unless override | `0` | `0` | **PASS** |  |
