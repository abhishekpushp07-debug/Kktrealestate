# Phase I reports — tie-out status · DB `kkt_c1300_tieout` · 2026-12-22T10:53:39+05:30

## collections-v2 — DONE
- **PASS** net Jama (receipt basis, all time) == Σ cleared receipts · report=`38391842200` raw=`38391842200`
- **PASS** net Jama == Σ ledger Jama rows (receipts + reversals) · report=`38391842200` raw=`38391842200`
- **PASS** FY total (cleared basis) == raw payments by cleared date · report=`16747114700` raw=`16747114700`
- **PASS** basis label present (cleared) · report=`Date basis: cleared` raw=`Date basis: cleared`
- **PASS** FY total (receipt basis) == raw payments by receipt date · report=`16747114700` raw=`16747114700`
- **PASS** basis label present (receipt) · report=`Date basis: receipt` raw=`Date basis: receipt`
- **PASS** FY total (clearance basis) == raw payments by clearance date · report=`16747114700` raw=`16747114700`
- **PASS** basis label present (clearance) · report=`Date basis: clearance` raw=`Date basis: clearance`
- **PASS** cleared basis == legacy collections (both: cheque on its clearing day) · report=`16747114700` raw=`16747114700`
- **PASS** Σ by project == total (total_paise) · report=`38391842200` raw=`38391842200`
- **PASS** Σ by block == total (total_paise) · report=`38391842200` raw=`38391842200`
- **PASS** Σ by bucket == total (total_paise) · report=`38391842200` raw=`38391842200`
- **PASS** Σ by mode == total (total_paise) · report=`38391842200` raw=`38391842200`
- **PASS** Σ by bank == total (total_paise) · report=`38391842200` raw=`38391842200`
- **PASS** Σ by rm == total (total_paise) · report=`38391842200` raw=`38391842200`
- **PASS** Σ by day == total (total_paise) · report=`38391842200` raw=`38391842200`

## outstanding-v2 — DONE
- **PASS** outstanding == Σ definitions.outstanding(summary) · report=`15719069900` raw=`15719069900`
- **PASS** advance held == Σ definitions.advance · report=`123439200` raw=`123439200`
- **PASS** net == outstanding − advance == Σ Udhar − Σ Jama (received + waived) · report=`(15595630700, 15595630700)` raw=`(15595630700, 15595630700)`
- **PASS** per booking: report net == ledger net == summary net; report outstanding == summary outstanding · report=`[]` raw=`[]`
- **PASS** outstanding == Home outstanding tile · report=`15719069900` raw=`15719069900`
- **PASS** bands Σ == outstanding · report=`15719069900` raw=`15719069900`
- **PASS** report bands == Σ definitions.ageing_bands · report=`{'Not due': 2658303000, '0-30': 10539741700, '31-60': 556309` raw=`{'Not due': 2658303000, '0-30': 10539741700, '31-60': 556309`
- **PASS** Σ by customer == total (outstanding_paise) · report=`15719069900` raw=`15719069900`
- **PASS** Σ by customer == total (net_balance_paise) · report=`15595630700` raw=`15595630700`
- **PASS** Σ by project == total (outstanding_paise) · report=`15719069900` raw=`15719069900`
- **PASS** Σ by project == total (net_balance_paise) · report=`15595630700` raw=`15595630700`
- **PASS** Σ by block == total (outstanding_paise) · report=`15719069900` raw=`15719069900`
- **PASS** Σ by block == total (net_balance_paise) · report=`15595630700` raw=`15595630700`

## demand-vs-collection — DONE
- **PASS** demanded == Σ non-void demands on live bookings + transfer / revision adjustments · report=`52794350600` raw=`52794350600`
- **PASS** collected == Σ demand.paid (live bookings) · report=`37337762100` raw=`37337762100`
- **PASS** Include cancelled − default == bridge line Cancelled bookings · report=`2811092000` raw=`2811092000`

## cash-vs-account — DONE
- **PASS** cash raised == Σ summary.cash_order_raised · report=`25169274000` raw=`25169274000`
- **PASS** account received == Σ summary.account_paid · report=`20299390800` raw=`20299390800`
- **PASS** cash agreed == Σ booking.cash_agreed · report=`28724749000` raw=`28724749000`
- **PASS** Σ by project == total (cash_balance_paise) · report=`8093362100` raw=`8093362100`
- **PASS** Σ by block == total (cash_balance_paise) · report=`8093362100` raw=`8093362100`
- **PASS** new sheet == cash-vs-account (group_by=project): 8 money totals · report=`{'cash_agreed_paise': 28724749000, 'cash_raised_paise': 2516` raw=`{'cash_agreed_paise': 28724749000, 'cash_raised_paise': 2516`
- **PASS** new sheet == cash-vs-account (group_by=booking): 8 money totals · report=`{'cash_agreed_paise': 28724749000, 'cash_raised_paise': 2516` raw=`{'cash_agreed_paise': 28724749000, 'cash_raised_paise': 2516`

## cheques — DONE
- **PASS** rows == cheque/DD payments · report=`136` raw=`136`
- **PASS** amount == Σ instrument amounts · report=`4700523400` raw=`4700523400`
- **PASS** new sheet == cheques: 1 money totals · report=`{'amount_paise': 4700523400}` raw=`{'amount_paise': 4700523400}`

## receivables-forecast — DONE
- **PASS** Σ forecast + Σ raised == Σ agreement (live bookings) · report=`59998780000` raw=`59998780000`
- **PASS** per booking: forecast == agreement − raised · report=`0` raw=`0`
- **PASS** Σ by project == total (expected_paise) · report=`7204429400` raw=`7204429400`
- **PASS** Σ by block == total (expected_paise) · report=`7204429400` raw=`7204429400`
- **PASS** Σ by booking == total (expected_paise) · report=`7204429400` raw=`7204429400`
- **PASS** Σ by stage == total (expected_paise) · report=`7204429400` raw=`7204429400`
- **PASS** Σ by month == total (expected_paise) · report=`7204429400` raw=`7204429400`
- **PASS** default grouping is tower → stage when no planned dates · report=`True` raw=`True`
- **PASS** stage grouping: one row per tower·stage, Σ == total · report=`7204429400` raw=`7204429400`
- **PASS** new sheet == receivables-forecast (group_by=stage): 3 money totals · report=`{'cash_paise': 4263922003, 'account_paise': 2940507397, 'exp` raw=`{'cash_paise': 4263922003, 'account_paise': 2940507397, 'exp`
- **PASS** new sheet == receivables-forecast (group_by=booking): 3 money totals · report=`{'cash_paise': 4263922003, 'account_paise': 2940507397, 'exp` raw=`{'cash_paise': 4263922003, 'account_paise': 2940507397, 'exp`

## cancellations — DONE
- **PASS** rows == Cancelled bookings · report=`7` raw=`7`
- **PASS** refund paid == Σ paid refunds · report=`46781700` raw=`46781700`
- **PASS** ledger REFUND rows == Σ paid refunds · report=`46781700` raw=`46781700`
- **PASS** Σ refund payable == existing Cancellations report · report=`326915800` raw=`326915800`
- **PASS** Σ refund paid == existing Cancellations report · report=`46781700` raw=`46781700`

## bank-receipts — DONE
- **PASS** cleared == Σ non-cash receipts received (cleared day) in range · report=`20983564100` raw=`20983564100`
- **PASS** cheques in hand == Σ receipts in hand at range end · report=`4000000` raw=`4000000`
- **PASS** Bank-wise + Cash == Collections (one identity, to the paisa) · report=`38391842200` raw=`38391842200`
- **PASS** new sheet == bank-receipts: 3 money totals · report=`{'cleared_paise': 10009995600, 'reversed_paise': -1100000, '` raw=`{'cleared_paise': 10009995600, 'reversed_paise': -1100000, '`
- **PASS** Collections == Bank-wise + Cash (this FY, to the paisa) · report=`21644727500` raw=`21644727500`
- **PASS** identity has no unnamed remainder · report=`0` raw=`0`

## other-charges — DONE
- **PASS** demanded == Σ other_charges.demanded · report=`761506800` raw=`761506800`
- **PASS** collected == Σ other_charges.(paid − waived) · report=`512490100` raw=`512490100`
- **PASS** collected == Σ Other ledger Jama (OTHER_CHARGE_PAYMENT + Other reversals/refunds) · report=`512490100` raw=`512490100`
- **PASS** Σ by project == total (demanded_paise) · report=`761506800` raw=`761506800`
- **PASS** Σ by booking == total (demanded_paise) · report=`761506800` raw=`761506800`
- **PASS** new sheet == other-charges (group_by=charge): 4 money totals · report=`{'agreed_paise': 915275200, 'demanded_paise': 761506800, 'co` raw=`{'agreed_paise': 915275200, 'demanded_paise': 761506800, 'co`
- **PASS** new sheet == other-charges (group_by=booking): 4 money totals · report=`{'agreed_paise': 915275200, 'demanded_paise': 761506800, 'co` raw=`{'agreed_paise': 915275200, 'demanded_paise': 761506800, 'co`

## roznamcha-summary — DONE
- **PASS** cash received == Σ cleared CASH receipts · report=`17409378100` raw=`17409378100`
- **PASS** deposits == Σ contra DEPOSIT · report=`16380200000` raw=`16380200000`
- **PASS** closing == opening + cash in − deposits + withdrawals − cash refunds · report=`1029178100` raw=`1029178100`
- **PASS** Σ by month == range total (cash in) · report=`17409378100` raw=`17409378100`
- **PASS** monthly closing == daily closing · report=`1029178100` raw=`1029178100`

## inventory — DONE
- **PASS** units by status == flats · report=`{'Available': 147, 'Booked': 87, 'Blocked': 2, 'Not for sale` raw=`{'Available': 147, 'Booked': 87, 'Blocked': 2, 'Not for sale`
- **PASS** sold value == Σ price of booked/sold flats · report=`56863380000` raw=`56863380000`

## sales-leads — DONE
- **PASS** leads == leads collection · report=`156` raw=`156`
- **PASS** converted == Converted leads · report=`89` raw=`89`

## site-visits — DONE
- **PASS** visits == site_visits · report=`89` raw=`89`
- **PASS** completed == Completed visits · report=`84` raw=`84`
- **PASS** Σ by project == total (scheduled) · report=`89` raw=`89`
- **PASS** Σ by month == total (scheduled) · report=`89` raw=`89`

## sales-team — DONE
- **PASS** sold value == Σ live agreement values · report=`59998780000` raw=`59998780000`
- **PASS** collections == Σ cleared receipts of live bookings · report=`37954369100` raw=`37954369100`
- **PASS** overdue == outstanding report overdue · report=`13060766900` raw=`13060766900`
- **PASS** Σ sold (all dates) == existing Sales team report · report=`59998780000` raw=`59998780000`
- **PASS** Σ bookings (all dates) == existing Sales team report · report=`88` raw=`88`

## construction-vs-plan — DONE
- **PASS** stage rows == Σ stages of active towers · report=`75` raw=`75`
- **PASS** stage demands == Σ ON_STAGE/ON_POSSESSION demands · report=`46048542000` raw=`46048542000`
- **PASS** subtotals == Σ their stage rows (demanded) · report=`46048542000` raw=`46048542000`
- **PASS** no tower name with leading/trailing space · report=`[]` raw=`[]`
- **PASS** GET /payments/demands honours block_id · report=`[]` raw=`[]`
- **PASS** Σ demanded == existing Construction vs plan · report=`46048542000` raw=`46048542000`
- **PASS** Σ collected == existing Construction vs plan · report=`29833733100` raw=`29833733100`
- **PASS** Σ balance == existing Construction vs plan · report=`16214808900` raw=`16214808900`

## service-sla — DONE
- **PASS** tickets == service_requests · report=`14` raw=`14`
- **PASS** requests / open / resolved == existing Service requests & SLA · report=`(14, 8, 6)` raw=`(14, 8, 6)`

## activity — DONE
- **PASS** audit actions == audit_logs the viewer may read (live log) · report=`29499` raw=`29499`
- **PASS** report + EL2-hidden rows == every audit row (live log) · report=`29611` raw=`29611`

## data-quality — DONE
- **PASS** open demands on cancelled bookings == 0 (integrity) · report=`0` raw=`0`
- **PASS** towers without stage plan excludes inactive towers · report=`0` raw=`0`
- **PASS** payment plans not summing 100 == 0 · report=`0` raw=`0`
- **PASS** integrity report ok · report=`True` raw=`True`

## customer-status — DONE
- **PASS** Σ Account dues + Σ Cash dues == instalment outstanding · report=`15470580700` raw=`15470580700`
- **PASS** rows == live bookings · report=`88` raw=`88`
- **PASS** Σ bills raised == Σ Cash + Account order raised · report=`52794350600` raw=`52794350600`
- **PASS** formula: raised − received − waived + advance == dues · report=`15470580700` raw=`15470580700`
- **PASS** final status kind == customer card, every booking · report=`0` raw=`0`
- **PASS** overdue days == customer card, every booking · report=`0` raw=`0`
- **PASS** ledger share state today == booking summary (as-of path) · report=`0` raw=`0`
- **PASS** as of 2026-03-31: instalment net dues == ledger rows dated on / before that day · report=`1626025600` raw=`1626025600`
- **PASS** as of 2026-03-31 instalment net + other-charge net == carried from before at 2026-04-01 · report=`1742802400` raw=`1742802400`
- **PASS** Σ project subtotals == total dues · report=`15470580700` raw=`15470580700`
- **PASS** Σ tower subtotals == project subtotal · report=`2` raw=`2`
- **PASS** formula bridge: total due == Overdue & ageing total due · report=`15719069900` raw=`15719069900`
- **PASS** Customer status bridge line == Bills vs Collection · report=`52794350600` raw=`52794350600`

## customer-ageing — DONE
- **PASS** Σ bands == Σ total due · report=`15719069900` raw=`15719069900`
- **PASS** Σ total due == Σ outstanding (definitions) of live bookings · report=`15719069900` raw=`15719069900`
- **PASS** rows == live bookings with dues · report=`55` raw=`55`
- **PASS** Σ total due == Outstanding & ageing report total · report=`15719069900` raw=`15719069900`

## advance-holders — DONE
- **PASS** Σ advance == Σ booking advance (definitions) · report=`123439200` raw=`123439200`

## call-list — DONE
- **PASS** Σ due == ageing Σ total due · report=`15719069900` raw=`15719069900`
- **PASS** Σ overdue == ageing Σ overdue · report=`13060766900` raw=`13060766900`
- **PASS** sorted oldest first · report=`True` raw=`True`

## kyc-pending — DONE
- **PASS** agreement pending == live bookings without signed agreement · report=`0` raw=`0`

## payment-behaviour — DONE
- **PASS** customers == customers with live bookings · report=`82` raw=`82`
- **PASS** on time ≤ bills due on every row · report=`True` raw=`True`

## customer-directory — DONE
- **PASS** rows == customers (not deleted) · report=`91` raw=`91`

## cancelled-customers — DONE
- **PASS** Σ refund payable == Σ cancellation refund · report=`326915800` raw=`326915800`
- **PASS** Σ refund paid == Σ refunds paid on cancelled bookings · report=`46781700` raw=`46781700`

## customer-statement — DONE
- **PASS** bills − received − waived == Σ last running balance · report=`463105400` raw=`463105400`
- **PASS** Σ bills == Σ booking Udhar · report=`465625400` raw=`465625400`

## collections — DONE
- **PASS** new sheet == collections-v2 (group_by=month): 7 money totals · report=`{'cash_paise': 11635831900, 'account_paise': 9812134800, 'ot` raw=`{'cash_paise': 11635831900, 'account_paise': 9812134800, 'ot`
- **PASS** new sheet == collections-v2 (group_by=receipt): 7 money totals · report=`{'cash_paise': 11635831900, 'account_paise': 9812134800, 'ot` raw=`{'cash_paise': 11635831900, 'account_paise': 9812134800, 'ot`
- **PASS** period 2026-04-01…2026-09-30 == existing report same period · report=`14897956700` raw=`14897956700`
- **PASS** identity: bank modes + cash mode == Collections · report=`21644727500` raw=`21644727500`
- **PASS** cheques in hand line == Bank-wise cheques in hand · report=`4000000` raw=`4000000`

## day-book — DONE
- **PASS** new sheet == roznamcha-summary (group_by=month): 5 money totals · report=`{'cash_in_paise': 11635831900, 'bank_in_paise': 10008895600,` raw=`{'cash_in_paise': 11635831900, 'bank_in_paise': 10008895600,`
- **PASS** new sheet == roznamcha-summary (group_by=day): 5 money totals · report=`{'cash_in_paise': 11635831900, 'bank_in_paise': 10008895600,` raw=`{'cash_in_paise': 11635831900, 'bank_in_paise': 10008895600,`

## bills-vs-collection — DONE
- **PASS** new sheet == demand-vs-collection: 5 money totals · report=`{'cash_demand_paise': 25174413000, 'account_demand_paise': 2` raw=`{'cash_demand_paise': 25174413000, 'account_demand_paise': 2`
- **PASS** default bill raised == Customer status bills raised · report=`52794350600` raw=`52794350600`
- **PASS** default view has no cancelled bookings · report=`0` raw=`0`

## outstanding — DONE
- **PASS** new sheet == outstanding-v2 (group_by=project): 7 money totals · report=`{'udhar_paise': 53554557300, 'jama_paise': 37954369100, 'wai` raw=`{'udhar_paise': 53554557300, 'jama_paise': 37954369100, 'wai`
- **PASS** new sheet == outstanding-v2 (group_by=booking): 7 money totals · report=`{'udhar_paise': 53554557300, 'jama_paise': 37954369100, 'wai` raw=`{'udhar_paise': 53554557300, 'jama_paise': 37954369100, 'wai`
- **PASS** filtered by one project == existing report filtered the same way · report=`92535000` raw=`92535000`

## waivers — DONE
- **PASS** new sheet == waiver-register: 2 money totals · report=`{'amount_paise': 6300000, 'gst_paise': 27500}` raw=`{'amount_paise': 6300000, 'gst_paise': 27500}`

## booking-register — DONE
- **PASS** Σ agreement value (Active + Completed) == bookings collection · report=`59998780000` raw=`59998780000`

## sales-summary — DONE
- **PASS** Σ bookings this FY == booking register (not cancelled) this FY · report=`35` raw=`35`
- **PASS** Σ agreement value this FY == booking register this FY · report=`22508900000` raw=`22508900000`

## discount-register — DONE
- **PASS** Σ discount (all dates) == existing Discount register · report=`417520000` raw=`417520000`
- **PASS** Σ discount (all dates) == booking register discount (Active + Completed) · report=`417520000` raw=`417520000`

## plan-position — DONE
- **PASS** Σ bills raised == Customer status · report=`52794350600` raw=`52794350600`
- **PASS** Σ received == Customer status Account + Cash received · report=`37443179100` raw=`37443179100`

## agreements — DONE
- **PASS** signed + pending == live bookings · report=`88` raw=`88`
- **PASS** signed == live bookings with an accepted plan · report=`88` raw=`88`

## transfers — DONE
- **PASS** changes == transfers + revisions + price events on bookings + plan changes in audit log (bookings that exist) · report=`10` raw=`10`

## realised-rate — DONE
- **PASS** Σ agreement value == Plan & stage position · report=`59998780000` raw=`59998780000`
- **PASS** Σ list − Σ agreement == Σ discount · report=`417520000` raw=`417520000`

## booking-health — DONE
- **PASS** Σ overdue == Customer status overdue · report=`13060766900` raw=`13060766900`
- **PASS** Σ total due == Customer status total due · report=`15719069900` raw=`15719069900`
- **PASS** healthy + watch + at risk == live bookings · report=`88` raw=`88`

## project-statement — DONE
- **PASS** SGH Σ bill raised == existing Project statement · report=`40269519800` raw=`40269519800`
- **PASS** SGH Σ received == existing Project statement · report=`24761866600` raw=`24761866600`
- **PASS** SGH Σ balance signed == existing Project statement · report=`-15503095700` raw=`-15503095700`

## inventory-status — DONE
- **PASS** Available flats (real layer) == existing Inventory control · report=`147` raw=`147`
- **PASS** Hold flats (real layer) == existing Inventory control · report=`0` raw=`0`
- **PASS** Blocked flats (real layer) == existing Inventory control · report=`2` raw=`2`
- **PASS** Booked flats (real layer) == existing Inventory control · report=`87` raw=`87`
- **PASS** Sold flats (real layer) == existing Inventory control · report=`1` raw=`1`
- **PASS** Available flats for a display-layer viewer == shown-as available in Inventory control · report=`147` raw=`147`
- **PASS** Hold flats for a display-layer viewer == shown-as hold in Inventory control · report=`0` raw=`0`
- **PASS** Sold flats for a display-layer viewer == shown-as sold in Inventory control · report=`90` raw=`90`
- **PASS** display-layer viewer sees no Booked / Blocked · report=`0` raw=`0`
- **PASS** Available flats for Sales (display layer) == shown-as available in Inventory control · report=`147` raw=`147`
- **PASS** Hold flats for Sales (display layer) == shown-as hold in Inventory control · report=`0` raw=`0`
- **PASS** Sold flats for Sales (display layer) == shown-as sold in Inventory control · report=`90` raw=`90`

## stacking-plan — DONE
- **PASS** cells == flats in Inventory status · report=`238` raw=`238`

## price-list — DONE
- **PASS** Σ list price of available flats == existing Inventory available value · report=`94365530000` raw=`94365530000`
- **PASS** unsold == available + hold in Inventory status · report=`147` raw=`147`

## hold-register — DONE
- **PASS** active holds == flats on Hold in the flats master · report=`0` raw=`0`
- **PASS** holds == existing Hold register active holds · report=`0` raw=`0`
- **PASS** lapsing within 48 h == existing Hold register expiring · report=`0` raw=`0`

## landowner — DONE
- **PASS** landowner units == existing Landowner share · report=`1` raw=`1`
- **PASS** masked units == existing Masked inventory · report=`0` raw=`0`

## parking — DONE
- **PASS** Allotted slots == parking slots master · report=`40` raw=`40`
- **PASS** Available slots == parking slots master · report=`92` raw=`92`

## stage-bills — DONE
- **PASS** Σ bills raised == Customer status · report=`52794350600` raw=`52794350600`
- **PASS** Σ received == Customer status Account + Cash · report=`37443179100` raw=`37443179100`
- **PASS** Σ instalment dues == Customer status · report=`15470580700` raw=`15470580700`

## sales-velocity — DONE
- **PASS** Σ unsold == Inventory status available + hold · report=`147` raw=`147`
- **PASS** Σ booked in the last 12 months == booking register same window · report=`49` raw=`49`

## lead-funnel — DONE
- **PASS** New (this FY) == existing Sales & leads funnel · report=`22` raw=`22`
- **PASS** Contacted (this FY) == existing Sales & leads funnel · report=`8` raw=`8`
- **PASS** Site Visit Scheduled (this FY) == existing Sales & leads funnel · report=`7` raw=`7`
- **PASS** Site Visit Done (this FY) == existing Sales & leads funnel · report=`1` raw=`1`
- **PASS** Negotiation (this FY) == existing Sales & leads funnel · report=`4` raw=`4`
- **PASS** Converted (this FY) == existing Sales & leads funnel · report=`32` raw=`32`
- **PASS** Lost (this FY) == existing Sales & leads funnel · report=`10` raw=`10`
- **PASS** Σ leads (this FY) == existing Sales & leads · report=`84` raw=`84`

## source-performance — DONE
- **PASS** Brochure leads / converted == existing Sales & leads · report=`(10, 6)` raw=`(10, 6)`
- **PASS** Broker leads / converted == existing Sales & leads · report=`(9, 5)` raw=`(9, 5)`
- **PASS** Campaign leads / converted == existing Sales & leads · report=`(4, 0)` raw=`(4, 0)`
- **PASS** Referral leads / converted == existing Sales & leads · report=`(8, 3)` raw=`(8, 3)`
- **PASS** Walk-in leads / converted == existing Sales & leads · report=`(22, 14)` raw=`(22, 14)`
- **PASS** Website leads / converted == existing Sales & leads · report=`(31, 4)` raw=`(31, 4)`

## lead-register — DONE
- **PASS** leads == leads master (live) · report=`156` raw=`156`

## follow-ups — DONE
- **PASS** overdue == existing Sales & leads follow-ups overdue (all dates) · report=`15` raw=`15`
- **PASS** R0 overdue / today / upcoming == raw leads (one definition) · report=`{'Overdue': 15, 'Today': 0, 'Upcoming': 0}` raw=`{'Overdue': 15, 'Today': 0, 'Upcoming': 0}`
- **PASS** R0 Home follow-ups due == overdue + today · report=`15` raw=`15`

## visit-register — DONE
- **PASS** completed / no-show / cancelled (this FY) == existing Site visit conversion · report=`(26, 2, 1)` raw=`(26, 2, 1)`
- **PASS** visits (this FY) == existing scheduled · report=`30` raw=`30`
- **PASS** booked after visit (this FY) == existing converted · report=`25` raw=`25`

## visit-conversion — DONE
- **PASS** scheduled / completed / booked == existing Site visit conversion · report=`(30, 26, 25)` raw=`(30, 26, 25)`

## lost-leads — DONE
- **PASS** lost == leads master status Lost · report=`15` raw=`15`

## response-time — DONE
- **PASS** responded + not yet == leads this FY (Lead funnel) · report=`84` raw=`84`
- **PASS** average first response (this FY) == existing Sales & leads avg_response_hours · report=`107.0` raw=`107.0`

## lead-ageing — DONE
- **PASS** open leads == leads master open stages · report=`52` raw=`52`

## team-pipeline — DONE
- **PASS** Σ open == Lead ageing open leads · report=`52` raw=`52`
- **PASS** Σ follow-ups overdue == Follow-ups overdue · report=`15` raw=`15`

## fin3-ledger — DONE
- **PASS** FIN-3 per-bill open + oldest_bill == ledger, 88 bookings: breaking = none · report=`0` raw=`0`
- **PASS** excused definition cases == the named still present (16 of 16; off-list: none) · report=`16` raw=`16`
- **PASS** named cases off the named list · report=`0` raw=`0`
- **PASS** FIN-5 Billed rows per bill == ledger per-bill open (PSPL1 excused): breaking = none · report=`0` raw=`0`

**225/225 PASS**
