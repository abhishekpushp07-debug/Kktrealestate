# Phase I reports — tie-out status · DB `kkt_eq_tie` · 2026-11-27T19:46:15+05:30

## collections-v2 — DONE
- **PASS** net Jama (receipt basis, all time) == Σ cleared receipts · report=`472168300000` raw=`472168300000`
- **PASS** net Jama == Σ ledger Jama rows (receipts + reversals) · report=`472168300000` raw=`472168300000`
- **PASS** FY total (cleared basis) == raw payments by cleared date · report=`185069600000` raw=`185069600000`
- **PASS** basis label present (cleared) · report=`Date basis: cleared` raw=`Date basis: cleared`
- **PASS** FY total (receipt basis) == raw payments by receipt date · report=`219292000000` raw=`219292000000`
- **PASS** basis label present (receipt) · report=`Date basis: receipt` raw=`Date basis: receipt`
- **PASS** FY total (clearance basis) == raw payments by clearance date · report=`0` raw=`0`
- **PASS** basis label present (clearance) · report=`Date basis: clearance` raw=`Date basis: clearance`
- **PASS** cleared basis == legacy collections (both: cheque on its clearing day) · report=`185069600000` raw=`185069600000`
- **PASS** Σ by project == total (total_paise) · report=`472168300000` raw=`472168300000`
- **PASS** Σ by block == total (total_paise) · report=`472168300000` raw=`472168300000`
- **PASS** Σ by bucket == total (total_paise) · report=`472168300000` raw=`472168300000`
- **PASS** Σ by mode == total (total_paise) · report=`472168300000` raw=`472168300000`
- **PASS** Σ by bank == total (total_paise) · report=`472168300000` raw=`472168300000`
- **PASS** Σ by rm == total (total_paise) · report=`472168300000` raw=`472168300000`
- **PASS** Σ by day == total (total_paise) · report=`472168300000` raw=`472168300000`

## outstanding-v2 — DONE
- **PASS** outstanding == Σ definitions.outstanding(summary) · report=`102050419300` raw=`102050419300`
- **PASS** advance held == Σ definitions.advance · report=`125443865000` raw=`125443865000`
- **PASS** net == outstanding − advance == Σ Udhar − Σ Jama (received + waived) · report=`(-23393445700, -23393445700)` raw=`(-23393445700, -23393445700)`
- **PASS** per booking: report net == ledger net == summary net; report outstanding == summary outstanding · report=`[]` raw=`[]`
- **PASS** outstanding == Home outstanding tile · report=`102050419300` raw=`102050419300`
- **PASS** bands Σ == outstanding · report=`102050419300` raw=`102050419300`
- **PASS** report bands == Σ definitions.ageing_bands · report=`{'Not due': 1336718400, '0-30': 2801419800, '31-60': 3328768` raw=`{'Not due': 1336718400, '0-30': 2801419800, '31-60': 3328768`
- **PASS** Σ by customer == total (outstanding_paise) · report=`102050419300` raw=`102050419300`
- **PASS** Σ by customer == total (net_balance_paise) · report=`-23393445700` raw=`-23393445700`
- **PASS** Σ by project == total (outstanding_paise) · report=`102050419300` raw=`102050419300`
- **PASS** Σ by project == total (net_balance_paise) · report=`-23393445700` raw=`-23393445700`
- **PASS** Σ by block == total (outstanding_paise) · report=`102050419300` raw=`102050419300`
- **PASS** Σ by block == total (net_balance_paise) · report=`-23393445700` raw=`-23393445700`

## demand-vs-collection — DONE
- **PASS** demanded == Σ non-void demands on live bookings + transfer / revision adjustments · report=`441892078000` raw=`441892078000`
- **PASS** collected == Σ demand.paid (live bookings) · report=`346724435000` raw=`346724435000`
- **PASS** Include cancelled − default == bridge line Cancelled bookings · report=`0` raw=`0`

## cash-vs-account — DONE
- **PASS** cash raised == Σ summary.cash_order_raised · report=`124586035000` raw=`124586035000`
- **PASS** account received == Σ summary.account_paid · report=`354748900000` raw=`354748900000`
- **PASS** cash agreed == Σ booking.cash_agreed · report=`210930000000` raw=`210930000000`
- **PASS** Σ by project == total (cash_balance_paise) · report=`33084705000` raw=`33084705000`
- **PASS** Σ by block == total (cash_balance_paise) · report=`33084705000` raw=`33084705000`
- **PASS** new sheet == cash-vs-account (group_by=project): 8 money totals · report=`{'cash_agreed_paise': 210930000000, 'cash_raised_paise': 124` raw=`{'cash_agreed_paise': 210930000000, 'cash_raised_paise': 124`
- **PASS** new sheet == cash-vs-account (group_by=booking): 8 money totals · report=`{'cash_agreed_paise': 210930000000, 'cash_raised_paise': 124` raw=`{'cash_agreed_paise': 210930000000, 'cash_raised_paise': 124`

## cheques — DONE
- **PASS** rows == cheque/DD payments · report=`3817` raw=`3817`
- **PASS** amount == Σ instrument amounts · report=`120220900000` raw=`120220900000`
- **PASS** new sheet == cheques: 1 money totals · report=`{'amount_paise': 120220900000}` raw=`{'amount_paise': 120220900000}`

## receivables-forecast — DONE
- **PASS** Σ forecast + Σ raised == Σ agreement (live bookings) · report=`749843960000` raw=`749843960000`
- **PASS** per booking: forecast == agreement − raised · report=`0` raw=`0`
- **PASS** Σ by project == total (expected_paise) · report=`307951882000` raw=`307951882000`
- **PASS** Σ by block == total (expected_paise) · report=`307951882000` raw=`307951882000`
- **PASS** Σ by booking == total (expected_paise) · report=`307951882000` raw=`307951882000`
- **PASS** Σ by stage == total (expected_paise) · report=`307951882000` raw=`307951882000`
- **PASS** Σ by month == total (expected_paise) · report=`307951882000` raw=`307951882000`
- **PASS** default grouping is tower → stage when no planned dates · report=`True` raw=`True`
- **PASS** stage grouping: one row per tower·stage, Σ == total · report=`307951882000` raw=`307951882000`
- **PASS** new sheet == receivables-forecast (group_by=stage): 3 money totals · report=`{'cash_paise': 86343965000, 'account_paise': 221607917000, '` raw=`{'cash_paise': 86343965000, 'account_paise': 221607917000, '`
- **PASS** new sheet == receivables-forecast (group_by=booking): 3 money totals · report=`{'cash_paise': 86343965000, 'account_paise': 221607917000, '` raw=`{'cash_paise': 86343965000, 'account_paise': 221607917000, '`

## cancellations — DONE
- **PASS** rows == Cancelled bookings · report=`0` raw=`0`
- **PASS** refund paid == Σ paid refunds · report=`0` raw=`0`
- **PASS** ledger REFUND rows == Σ paid refunds · report=`0` raw=`0`
- **PASS** Σ refund payable == existing Cancellations report · report=`0` raw=`0`
- **PASS** Σ refund paid == existing Cancellations report · report=`0` raw=`0`

## bank-receipts — DONE
- **PASS** cleared == Σ non-cash receipts received (cleared day) in range · report=`354748900000` raw=`354748900000`
- **PASS** cheques in hand == Σ receipts in hand at range end · report=`29803800000` raw=`29803800000`
- **PASS** Bank-wise + Cash == Collections (one identity, to the paisa) · report=`472168300000` raw=`472168300000`
- **PASS** new sheet == bank-receipts: 3 money totals · report=`{'cleared_paise': 224196000000, 'reversed_paise': 0, 'total_` raw=`{'cleared_paise': 224196000000, 'reversed_paise': 0, 'total_`
- **PASS** Collections == Bank-wise + Cash (this FY, to the paisa) · report=`286906800000` raw=`286906800000`
- **PASS** identity has no unnamed remainder · report=`0` raw=`0`

## other-charges — DONE
- **PASS** demanded == Σ other_charges.demanded · report=`6882776300` raw=`6882776300`
- **PASS** collected == Σ other_charges.(paid − waived) · report=`0` raw=`0`
- **PASS** collected == Σ Other ledger Jama (OTHER_CHARGE_PAYMENT + Other reversals/refunds) · report=`0` raw=`0`
- **PASS** Σ by project == total (demanded_paise) · report=`6882776300` raw=`6882776300`
- **PASS** Σ by booking == total (demanded_paise) · report=`6882776300` raw=`6882776300`
- **PASS** new sheet == other-charges (group_by=charge): 4 money totals · report=`{'agreed_paise': 11776118000, 'demanded_paise': 6882776300, ` raw=`{'agreed_paise': 11776118000, 'demanded_paise': 6882776300, `
- **PASS** new sheet == other-charges (group_by=booking): 4 money totals · report=`{'agreed_paise': 11776118000, 'demanded_paise': 6882776300, ` raw=`{'agreed_paise': 11776118000, 'demanded_paise': 6882776300, `

## roznamcha-summary — DONE
- **PASS** cash received == Σ cleared CASH receipts · report=`117419400000` raw=`117419400000`
- **PASS** deposits == Σ contra DEPOSIT · report=`50000000` raw=`50000000`
- **PASS** closing == opening + cash in − deposits + withdrawals − cash refunds · report=`117369400000` raw=`117369400000`
- **PASS** Σ by month == range total (cash in) · report=`117419400000` raw=`117419400000`
- **PASS** monthly closing == daily closing · report=`117369400000` raw=`117369400000`

## inventory — DONE
- **PASS** units by status == flats · report=`{'Booked': 1500, 'Available': 664, 'Blocked': 2}` raw=`{'Booked': 1500, 'Available': 664, 'Blocked': 2}`
- **PASS** sold value == Σ price of booked/sold flats · report=`689931000000` raw=`689931000000`

## sales-leads — DONE
- **PASS** leads == leads collection · report=`3079` raw=`3079`
- **PASS** converted == Converted leads · report=`3071` raw=`3071`

## site-visits — DONE
- **PASS** visits == site_visits · report=`135` raw=`135`
- **PASS** completed == Completed visits · report=`2` raw=`2`
- **PASS** Σ by project == total (scheduled) · report=`135` raw=`135`
- **PASS** Σ by month == total (scheduled) · report=`135` raw=`135`

## sales-team — DONE
- **PASS** sold value == Σ live agreement values · report=`749843960000` raw=`749843960000`
- **PASS** collections == Σ cleared receipts of live bookings · report=`472168300000` raw=`472168300000`
- **PASS** overdue == outstanding report overdue · report=`100713700900` raw=`100713700900`
- **PASS** Σ sold (all dates) == existing Sales team report · report=`749843960000` raw=`749843960000`
- **PASS** Σ bookings (all dates) == existing Sales team report · report=`1500` raw=`1500`

## construction-vs-plan — DONE
- **PASS** stage rows == Σ stages of active towers · report=`62` raw=`62`
- **PASS** stage demands == Σ ON_STAGE/ON_POSSESSION demands · report=`9388137000` raw=`9388137000`
- **PASS** subtotals == Σ their stage rows (demanded) · report=`9388137000` raw=`9388137000`
- **PASS** no tower name with leading/trailing space · report=`[]` raw=`[]`
- **PASS** GET /payments/demands honours block_id · report=`[]` raw=`[]`
- **PASS** Σ demanded == existing Construction vs plan · report=`9388137000` raw=`9388137000`
- **PASS** Σ collected == existing Construction vs plan · report=`6909597000` raw=`6909597000`
- **PASS** Σ balance == existing Construction vs plan · report=`2478540000` raw=`2478540000`

## service-sla — DONE
- **PASS** tickets == service_requests · report=`200` raw=`200`
- **PASS** requests / open / resolved == existing Service requests & SLA · report=`(200, 200, 0)` raw=`(200, 200, 0)`

## activity — DONE
- **PASS** audit actions == audit_logs (live log) · report=`135783` raw=`135783`

## data-quality — DONE
- **PASS** open demands on cancelled bookings == 0 (integrity) · report=`0` raw=`0`
- **PASS** towers without stage plan excludes inactive towers · report=`0` raw=`0`
- **PASS** payment plans not summing 100 == 0 · report=`0` raw=`0`
- **PASS** integrity report ok · report=`True` raw=`True`

## customer-status — DONE
- **PASS** Σ Account dues + Σ Cash dues == instalment outstanding · report=`95167643000` raw=`95167643000`
- **PASS** rows == live bookings · report=`1500` raw=`1500`
- **PASS** Σ bills raised == Σ Cash + Account order raised · report=`441892078000` raw=`441892078000`
- **PASS** formula: raised − received − waived + advance == dues · report=`95167643000` raw=`95167643000`
- **PASS** final status kind == customer card, every booking · report=`0` raw=`0`
- **PASS** overdue days == customer card, every booking · report=`0` raw=`0`
- **PASS** ledger share state today == booking summary (as-of path) · report=`0` raw=`0`
- **PASS** as of 2026-03-31: instalment net dues == ledger rows dated on / before that day · report=`-185261500000` raw=`-185261500000`
- **PASS** as of 2026-03-31 instalment net + other-charge net == carried from before at 2026-04-01 · report=`-185261500000` raw=`-185261500000`
- **PASS** Σ project subtotals == total dues · report=`95167643000` raw=`95167643000`
- **PASS** Σ tower subtotals == project subtotal · report=`6` raw=`6`
- **PASS** formula bridge: total due == Overdue & ageing total due · report=`102050419300` raw=`102050419300`
- **PASS** Customer status bridge line == Bills vs Collection · report=`441892078000` raw=`441892078000`

## customer-ageing — DONE
- **PASS** Σ bands == Σ total due · report=`102050419300` raw=`102050419300`
- **PASS** Σ total due == Σ outstanding (definitions) of live bookings · report=`102050419300` raw=`102050419300`
- **PASS** rows == live bookings with dues · report=`1500` raw=`1500`
- **PASS** Σ total due == Outstanding & ageing report total · report=`102050419300` raw=`102050419300`

## advance-holders — DONE
- **PASS** Σ advance == Σ booking advance (definitions) · report=`125443865000` raw=`125443865000`

## call-list — DONE
- **PASS** Σ due == ageing Σ total due · report=`102050419300` raw=`102050419300`
- **PASS** Σ overdue == ageing Σ overdue · report=`100713700900` raw=`100713700900`
- **PASS** sorted oldest first · report=`True` raw=`True`

## kyc-pending — DONE
- **PASS** agreement pending == live bookings without signed agreement · report=`0` raw=`0`

## payment-behaviour — DONE
- **PASS** customers == customers with live bookings · report=`1500` raw=`1500`
- **PASS** on time ≤ bills due on every row · report=`True` raw=`True`

## customer-directory — DONE
- **PASS** rows == customers (not deleted) · report=`2000` raw=`2000`

## cancelled-customers — DONE
- **PASS** Σ refund payable == Σ cancellation refund · report=`0` raw=`0`
- **PASS** Σ refund paid == Σ refunds paid on cancelled bookings · report=`0` raw=`0`

## customer-statement — DONE
- **PASS** bills − received − waived == Σ last running balance · report=`-62437000` raw=`-62437000`
- **PASS** Σ bills == Σ booking Udhar · report=`240363000` raw=`240363000`

## collections — DONE
- **PASS** new sheet == collections-v2 (group_by=month): 7 money totals · report=`{'cash_paise': 62710800000, 'account_paise': 224196000000, '` raw=`{'cash_paise': 62710800000, 'account_paise': 224196000000, '`
- **PASS** new sheet == collections-v2 (group_by=receipt): 7 money totals · report=`{'cash_paise': 62710800000, 'account_paise': 224196000000, '` raw=`{'cash_paise': 62710800000, 'account_paise': 224196000000, '`
- **PASS** period 2026-04-01…2026-09-30 == existing report same period · report=`168292100000` raw=`168292100000`
- **PASS** identity: bank modes + cash mode == Collections · report=`286906800000` raw=`286906800000`
- **PASS** cheques in hand line == Bank-wise cheques in hand · report=`29803800000` raw=`29803800000`

## day-book — DONE
- **PASS** new sheet == roznamcha-summary (group_by=month): 5 money totals · report=`{'cash_in_paise': 62710800000, 'bank_in_paise': 189926200000` raw=`{'cash_in_paise': 62710800000, 'bank_in_paise': 189926200000`
- **PASS** new sheet == roznamcha-summary (group_by=day): 5 money totals · report=`{'cash_in_paise': 62710800000, 'bank_in_paise': 189926200000` raw=`{'cash_in_paise': 62710800000, 'bank_in_paise': 189926200000`

## bills-vs-collection — DONE
- **PASS** new sheet == demand-vs-collection: 5 money totals · report=`{'cash_demand_paise': 124586035000, 'account_demand_paise': ` raw=`{'cash_demand_paise': 124586035000, 'account_demand_paise': `
- **PASS** default bill raised == Customer status bills raised · report=`441892078000` raw=`441892078000`
- **PASS** default view has no cancelled bookings · report=`0` raw=`0`

## outstanding — DONE
- **PASS** new sheet == outstanding-v2 (group_by=project): 7 money totals · report=`{'udhar_paise': 448774854300, 'jama_paise': 472168300000, 'w` raw=`{'udhar_paise': 448774854300, 'jama_paise': 472168300000, 'w`
- **PASS** new sheet == outstanding-v2 (group_by=booking): 7 money totals · report=`{'udhar_paise': 448774854300, 'jama_paise': 472168300000, 'w` raw=`{'udhar_paise': 448774854300, 'jama_paise': 472168300000, 'w`
- **PASS** filtered by one project == existing report filtered the same way · report=`2991182000` raw=`2991182000`

## waivers — DONE
- **PASS** new sheet == waiver-register: 2 money totals · report=`{'amount_paise': 0, 'gst_paise': 0}` raw=`{'amount_paise': 0, 'gst_paise': 0}`

## booking-register — DONE
- **PASS** Σ agreement value (Active + Completed) == bookings collection · report=`749843960000` raw=`749843960000`

## sales-summary — DONE
- **PASS** Σ bookings this FY == booking register (not cancelled) this FY · report=`361` raw=`361`
- **PASS** Σ agreement value this FY == booking register this FY · report=`180202040000` raw=`180202040000`

## discount-register — DONE
- **PASS** Σ discount (all dates) == existing Discount register · report=`0` raw=`0`
- **PASS** Σ discount (all dates) == booking register discount (Active + Completed) · report=`0` raw=`0`

## plan-position — DONE
- **PASS** Σ bills raised == Customer status · report=`441892078000` raw=`441892078000`
- **PASS** Σ received == Customer status Account + Cash received · report=`472168300000` raw=`472168300000`

## agreements — DONE
- **PASS** signed + pending == live bookings · report=`1500` raw=`1500`
- **PASS** signed == live bookings with an accepted plan · report=`1500` raw=`1500`

## transfers — DONE
- **PASS** changes == transfers + revisions + price events on bookings + plan changes in audit log (bookings that exist) · report=`0` raw=`0`

## realised-rate — DONE
- **PASS** Σ agreement value == Plan & stage position · report=`749843960000` raw=`749843960000`
- **PASS** Σ list − Σ agreement == Σ discount · report=`0` raw=`0`

## booking-health — DONE
- **PASS** Σ overdue == Customer status overdue · report=`100713700900` raw=`100713700900`
- **PASS** Σ total due == Customer status total due · report=`102050419300` raw=`102050419300`
- **PASS** healthy + watch + at risk == live bookings · report=`1500` raw=`1500`

## project-statement — DONE
- **PASS** SGH Σ bill raised == existing Project statement · report=`23643114800` raw=`23643114800`
- **PASS** SGH Σ received == existing Project statement · report=`67768600000` raw=`67768600000`
- **PASS** SGH Σ balance signed == existing Project statement · report=`44125485200` raw=`44125485200`

## inventory-status — DONE
- **PASS** Available flats (real layer) == existing Inventory control · report=`664` raw=`664`
- **PASS** Hold flats (real layer) == existing Inventory control · report=`0` raw=`0`
- **PASS** Blocked flats (real layer) == existing Inventory control · report=`2` raw=`2`
- **PASS** Booked flats (real layer) == existing Inventory control · report=`1500` raw=`1500`
- **PASS** Sold flats (real layer) == existing Inventory control · report=`0` raw=`0`
- **PASS** Available flats for a display-layer viewer == shown-as available in Inventory control · report=`664` raw=`664`
- **PASS** Hold flats for a display-layer viewer == shown-as hold in Inventory control · report=`0` raw=`0`
- **PASS** Sold flats for a display-layer viewer == shown-as sold in Inventory control · report=`1502` raw=`1502`
- **PASS** display-layer viewer sees no Booked / Blocked · report=`0` raw=`0`
- **PASS** Available flats for Sales (display layer) == shown-as available in Inventory control · report=`664` raw=`664`
- **PASS** Hold flats for Sales (display layer) == shown-as hold in Inventory control · report=`0` raw=`0`
- **PASS** Sold flats for Sales (display layer) == shown-as sold in Inventory control · report=`1502` raw=`1502`

## stacking-plan — DONE
- **PASS** cells == flats in Inventory status · report=`2166` raw=`2166`

## price-list — DONE
- **PASS** Σ list price of available flats == existing Inventory available value · report=`33807200000` raw=`33807200000`
- **PASS** unsold == available + hold in Inventory status · report=`664` raw=`664`

## hold-register — DONE
- **PASS** active holds == flats on Hold in the flats master · report=`0` raw=`0`
- **PASS** holds == existing Hold register active holds · report=`0` raw=`0`
- **PASS** lapsing within 48 h == existing Hold register expiring · report=`0` raw=`0`

## landowner — DONE
- **PASS** landowner units == existing Landowner share · report=`0` raw=`0`
- **PASS** masked units == existing Masked inventory · report=`0` raw=`0`

## parking — DONE
- **PASS** Attached slots == parking slots master · report=`6` raw=`6`
- **PASS** Available slots == parking slots master · report=`126` raw=`126`

## stage-bills — DONE
- **PASS** Σ bills raised == Customer status · report=`441892078000` raw=`441892078000`
- **PASS** Σ received == Customer status Account + Cash · report=`472168300000` raw=`472168300000`
- **PASS** Σ instalment dues == Customer status · report=`95167643000` raw=`95167643000`

## sales-velocity — DONE
- **PASS** Σ unsold == Inventory status available + hold · report=`664` raw=`664`
- **PASS** Σ booked in the last 12 months == booking register same window · report=`567` raw=`567`

## lead-funnel — DONE
- **PASS** New (this FY) == existing Sales & leads funnel · report=`2` raw=`2`
- **PASS** Contacted (this FY) == existing Sales & leads funnel · report=`2` raw=`2`
- **PASS** Site Visit Scheduled (this FY) == existing Sales & leads funnel · report=`1` raw=`1`
- **PASS** Site Visit Done (this FY) == existing Sales & leads funnel · report=`1` raw=`1`
- **PASS** Negotiation (this FY) == existing Sales & leads funnel · report=`1` raw=`1`
- **PASS** Converted (this FY) == existing Sales & leads funnel · report=`3071` raw=`3071`
- **PASS** Lost (this FY) == existing Sales & leads funnel · report=`1` raw=`1`
- **PASS** Σ leads (this FY) == existing Sales & leads · report=`3079` raw=`3079`

## source-performance — DONE
- **PASS** Website leads / converted == existing Sales & leads · report=`(2, 0)` raw=`(2, 0)`
- **PASS** Walk-in leads / converted == existing Sales & leads · report=`(3073, 3071)` raw=`(3073, 3071)`
- **PASS** Referral leads / converted == existing Sales & leads · report=`(2, 0)` raw=`(2, 0)`
- **PASS** Broker leads / converted == existing Sales & leads · report=`(1, 0)` raw=`(1, 0)`
- **PASS** Campaign leads / converted == existing Sales & leads · report=`(1, 0)` raw=`(1, 0)`

## lead-register — DONE
- **PASS** leads == leads master (live) · report=`3079` raw=`3079`

## follow-ups — DONE
- **PASS** overdue == existing Sales & leads follow-ups overdue (all dates) · report=`7` raw=`7`
- **PASS** R0 overdue / today / upcoming == raw leads (one definition) · report=`{'Overdue': 7, 'Today': 0, 'Upcoming': 0}` raw=`{'Overdue': 7, 'Today': 0, 'Upcoming': 0}`
- **PASS** R0 Home follow-ups due == overdue + today · report=`7` raw=`7`

## visit-register — DONE
- **PASS** completed / no-show / cancelled (this FY) == existing Site visit conversion · report=`(2, 1, 0)` raw=`(2, 1, 0)`
- **PASS** visits (this FY) == existing scheduled · report=`53` raw=`53`
- **PASS** booked after visit (this FY) == existing converted · report=`0` raw=`0`

## visit-conversion — DONE
- **PASS** scheduled / completed / booked == existing Site visit conversion · report=`(53, 2, 0)` raw=`(53, 2, 0)`

## lost-leads — DONE
- **PASS** lost == leads master status Lost · report=`1` raw=`1`

## response-time — DONE
- **PASS** responded + not yet == leads this FY (Lead funnel) · report=`3079` raw=`3079`
- **PASS** average first response (this FY) == existing Sales & leads avg_response_hours · report=`-0.8` raw=`-0.8`

## lead-ageing — DONE
- **PASS** open leads == leads master open stages · report=`7` raw=`7`

## team-pipeline — DONE
- **PASS** Σ open == Lead ageing open leads · report=`7` raw=`7`
- **PASS** Σ follow-ups overdue == Follow-ups overdue · report=`7` raw=`7`

**219/219 PASS**
