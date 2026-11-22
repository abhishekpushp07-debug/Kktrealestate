# Phase I reports — tie-out status · DB `test_database` · 2026-11-22T11:19:52+05:30

## collections-v2 — DONE
- **PASS** net Jama (receipt basis, all time) == Σ cleared receipts · report=`37403708200` raw=`37403708200`
- **PASS** net Jama == Σ ledger Jama rows (receipts + reversals) · report=`37403708200` raw=`37403708200`
- **PASS** FY total (cleared basis) == raw payments by cleared date · report=`16747114700` raw=`16747114700`
- **PASS** basis label present (cleared) · report=`Date basis: cleared` raw=`Date basis: cleared`
- **PASS** FY total (receipt basis) == raw payments by receipt date · report=`16747114700` raw=`16747114700`
- **PASS** basis label present (receipt) · report=`Date basis: receipt` raw=`Date basis: receipt`
- **PASS** FY total (clearance basis) == raw payments by clearance date · report=`16747114700` raw=`16747114700`
- **PASS** basis label present (clearance) · report=`Date basis: clearance` raw=`Date basis: clearance`
- **PASS** cleared basis == legacy collections (both: cheque on its clearing day) · report=`16747114700` raw=`16747114700`
- **PASS** Σ by project == total (total_paise) · report=`37403708200` raw=`37403708200`
- **PASS** Σ by block == total (total_paise) · report=`37403708200` raw=`37403708200`
- **PASS** Σ by bucket == total (total_paise) · report=`37403708200` raw=`37403708200`
- **PASS** Σ by mode == total (total_paise) · report=`37403708200` raw=`37403708200`
- **PASS** Σ by bank == total (total_paise) · report=`37403708200` raw=`37403708200`
- **PASS** Σ by rm == total (total_paise) · report=`37403708200` raw=`37403708200`
- **PASS** Σ by day == total (total_paise) · report=`37403708200` raw=`37403708200`

## outstanding-v2 — DONE
- **PASS** outstanding == Σ definitions.outstanding(summary) · report=`6175805100` raw=`6175805100`
- **PASS** advance held == Σ definitions.advance · report=`213046800` raw=`213046800`
- **PASS** net == outstanding − advance == Σ Udhar − Σ Jama (received + waived) · report=`(5962758300, 5962758300)` raw=`(5962758300, 5962758300)`
- **PASS** per booking: report net == ledger net == summary net; report outstanding == summary outstanding · report=`[]` raw=`[]`
- **PASS** outstanding == Home outstanding tile · report=`6175805100` raw=`6175805100`
- **PASS** bands Σ == outstanding · report=`6175805100` raw=`6175805100`
- **PASS** report bands == Σ definitions.ageing_bands · report=`{'Not due': 3654679900, '0-30': 556309600, '31-60': 35851720` raw=`{'Not due': 3654679900, '0-30': 556309600, '31-60': 35851720`
- **PASS** Σ by customer == total (outstanding_paise) · report=`6175805100` raw=`6175805100`
- **PASS** Σ by customer == total (net_balance_paise) · report=`5962758300` raw=`5962758300`
- **PASS** Σ by project == total (outstanding_paise) · report=`6175805100` raw=`6175805100`
- **PASS** Σ by project == total (net_balance_paise) · report=`5962758300` raw=`5962758300`
- **PASS** Σ by block == total (outstanding_paise) · report=`6175805100` raw=`6175805100`
- **PASS** Σ by block == total (net_balance_paise) · report=`5962758300` raw=`5962758300`

## demand-vs-collection — DONE
- **PASS** demanded == Σ non-void demands on live bookings + transfer / revision adjustments · report=`42582153500` raw=`42582153500`
- **PASS** collected == Σ demand.paid (live bookings) · report=`36569810500` raw=`36569810500`
- **PASS** Include cancelled − default == bridge line Cancelled bookings · report=`281052000` raw=`281052000`

## cash-vs-account — DONE
- **PASS** cash raised == Σ summary.cash_order_raised · report=`19252467200` raw=`19252467200`
- **PASS** account received == Σ summary.account_paid · report=`20423068800` raw=`20423068800`
- **PASS** cash agreed == Σ booking.cash_agreed · report=`27646657000` raw=`27646657000`
- **PASS** Σ by project == total (cash_balance_paise) · report=`2978677300` raw=`2978677300`
- **PASS** Σ by block == total (cash_balance_paise) · report=`2978677300` raw=`2978677300`
- **PASS** new sheet == cash-vs-account (group_by=project): 8 money totals · report=`{'cash_agreed_paise': 27646657000, 'cash_raised_paise': 1925` raw=`{'cash_agreed_paise': 27646657000, 'cash_raised_paise': 1925`
- **PASS** new sheet == cash-vs-account (group_by=booking): 8 money totals · report=`{'cash_agreed_paise': 27646657000, 'cash_raised_paise': 1925` raw=`{'cash_agreed_paise': 27646657000, 'cash_raised_paise': 1925`

## cheques — DONE
- **PASS** rows == cheque/DD payments · report=`134` raw=`134`
- **PASS** amount == Σ instrument amounts · report=`4700323400` raw=`4700323400`
- **PASS** new sheet == cheques: 1 money totals · report=`{'amount_paise': 4700323400}` raw=`{'amount_paise': 4700323400}`

## receivables-forecast — DONE
- **PASS** Σ forecast + Σ raised == Σ agreement (live bookings) · report=`57189460000` raw=`57189460000`
- **PASS** per booking: forecast == agreement − raised · report=`0` raw=`0`
- **PASS** Σ by project == total (expected_paise) · report=`14607306500` raw=`14607306500`
- **PASS** Σ by block == total (expected_paise) · report=`14607306500` raw=`14607306500`
- **PASS** Σ by booking == total (expected_paise) · report=`14607306500` raw=`14607306500`
- **PASS** Σ by stage == total (expected_paise) · report=`14607306500` raw=`14607306500`
- **PASS** Σ by month == total (expected_paise) · report=`14607306500` raw=`14607306500`
- **PASS** default grouping is tower → stage when no planned dates · report=`True` raw=`True`
- **PASS** stage grouping: one row per tower·stage, Σ == total · report=`14607306500` raw=`14607306500`
- **PASS** new sheet == receivables-forecast (group_by=stage): 3 money totals · report=`{'cash_paise': 8394189800, 'account_paise': 6213116700, 'exp` raw=`{'cash_paise': 8394189800, 'account_paise': 6213116700, 'exp`
- **PASS** new sheet == receivables-forecast (group_by=booking): 3 money totals · report=`{'cash_paise': 8394189800, 'account_paise': 6213116700, 'exp` raw=`{'cash_paise': 8394189800, 'account_paise': 6213116700, 'exp`

## cancellations — DONE
- **PASS** rows == Cancelled bookings · report=`2` raw=`2`
- **PASS** refund paid == Σ paid refunds · report=`46541700` raw=`46541700`
- **PASS** ledger REFUND rows == Σ paid refunds · report=`46541700` raw=`46541700`
- **PASS** Σ refund payable == existing Cancellations report · report=`46541700` raw=`46541700`
- **PASS** Σ refund paid == existing Cancellations report · report=`46541700` raw=`46541700`

## bank-receipts — DONE
- **PASS** cleared == Σ non-cash receipts received (cleared day) in range · report=`20983564100` raw=`20983564100`
- **PASS** cheques in hand == Σ receipts in hand at range end · report=`4000000` raw=`4000000`
- **PASS** Bank-wise + Cash == Collections (one identity, to the paisa) · report=`37403708200` raw=`37403708200`
- **PASS** new sheet == bank-receipts: 3 money totals · report=`{'cleared_paise': 10009995600, 'reversed_paise': -1100000, '` raw=`{'cleared_paise': 10009995600, 'reversed_paise': -1100000, '`
- **PASS** Collections == Bank-wise + Cash (this FY, to the paisa) · report=`20656593500` raw=`20656593500`
- **PASS** identity has no unnamed remainder · report=`0` raw=`0`

## other-charges — DONE
- **PASS** demanded == Σ other_charges.demanded · report=`662926000` raw=`662926000`
- **PASS** collected == Σ other_charges.(paid − waived) · report=`513030100` raw=`513030100`
- **PASS** collected == Σ Other ledger Jama (OTHER_CHARGE_PAYMENT + Other reversals/refunds) · report=`513030100` raw=`513030100`
- **PASS** Σ by project == total (demanded_paise) · report=`662926000` raw=`662926000`
- **PASS** Σ by booking == total (demanded_paise) · report=`662926000` raw=`662926000`
- **PASS** new sheet == other-charges (group_by=charge): 4 money totals · report=`{'agreed_paise': 746914200, 'demanded_paise': 662926000, 'co` raw=`{'agreed_paise': 746914200, 'demanded_paise': 662926000, 'co`
- **PASS** new sheet == other-charges (group_by=booking): 4 money totals · report=`{'agreed_paise': 746914200, 'demanded_paise': 662926000, 'co` raw=`{'agreed_paise': 746914200, 'demanded_paise': 662926000, 'co`

## roznamcha-summary — DONE
- **PASS** cash received == Σ cleared CASH receipts · report=`16421244100` raw=`16421244100`
- **PASS** deposits == Σ contra DEPOSIT · report=`16380200000` raw=`16380200000`
- **PASS** closing == opening + cash in − deposits + withdrawals − cash refunds · report=`41044100` raw=`41044100`
- **PASS** Σ by month == range total (cash in) · report=`16421244100` raw=`16421244100`
- **PASS** monthly closing == daily closing · report=`41044100` raw=`41044100`

## inventory — DONE
- **PASS** units by status == flats · report=`{'Available': 99, 'Blocked': 1, 'Booked': 82, 'Hold': 3, 'So` raw=`{'Available': 99, 'Blocked': 1, 'Booked': 82, 'Hold': 3, 'So`
- **PASS** sold value == Σ price of booked/sold flats · report=`54299460000` raw=`54299460000`

## sales-leads — DONE
- **PASS** leads == leads collection · report=`127` raw=`127`
- **PASS** converted == Converted leads · report=`83` raw=`83`

## site-visits — DONE
- **PASS** visits == site_visits · report=`87` raw=`87`
- **PASS** completed == Completed visits · report=`83` raw=`83`
- **PASS** Σ by project == total (scheduled) · report=`87` raw=`87`
- **PASS** Σ by month == total (scheduled) · report=`87` raw=`87`

## sales-team — DONE
- **PASS** sold value == Σ live agreement values · report=`57189460000` raw=`57189460000`
- **PASS** collections == Σ cleared receipts of live bookings · report=`37277795200` raw=`37277795200`
- **PASS** overdue == outstanding report overdue · report=`2521125200` raw=`2521125200`
- **PASS** Σ sold (all dates) == existing Sales team report · report=`57189460000` raw=`57189460000`
- **PASS** Σ bookings (all dates) == existing Sales team report · report=`83` raw=`83`

## construction-vs-plan — DONE
- **PASS** stage rows == Σ stages of active towers · report=`46` raw=`46`
- **PASS** stage demands == Σ ON_STAGE/ON_POSSESSION demands · report=`35531446500` raw=`35531446500`
- **PASS** subtotals == Σ their stage rows (demanded) · report=`35531446500` raw=`35531446500`
- **PASS** no tower name with leading/trailing space · report=`[]` raw=`[]`
- **PASS** GET /payments/demands honours block_id · report=`[]` raw=`[]`
- **PASS** Σ demanded == existing Construction vs plan · report=`35531446500` raw=`35531446500`
- **PASS** Σ collected == existing Construction vs plan · report=`29744025500` raw=`29744025500`
- **PASS** Σ balance == existing Construction vs plan · report=`5787421000` raw=`5787421000`

## service-sla — DONE
- **PASS** tickets == service_requests · report=`14` raw=`14`
- **PASS** requests / open / resolved == existing Service requests & SLA · report=`(14, 8, 6)` raw=`(14, 8, 6)`

## activity — DONE
- **PASS** audit actions == audit_logs (live log) · report=`245417` raw=`245417`

## data-quality — DONE
- **PASS** open demands on cancelled bookings == 0 (integrity) · report=`0` raw=`0`
- **PASS** towers without stage plan excludes inactive towers · report=`0` raw=`0`
- **PASS** payment plans not summing 100 == 0 · report=`0` raw=`0`
- **PASS** integrity report ok · report=`True` raw=`True`

## customer-status — DONE
- **PASS** Σ Account dues + Σ Cash dues == instalment outstanding · report=`6026435200` raw=`6026435200`
- **PASS** rows == live bookings · report=`83` raw=`83`
- **PASS** Σ bills raised == Σ Cash + Account order raised · report=`42582153500` raw=`42582153500`
- **PASS** formula: raised − received − waived + advance == dues · report=`6026435200` raw=`6026435200`
- **PASS** final status kind == customer card, every booking · report=`0` raw=`0`
- **PASS** overdue days == customer card, every booking · report=`0` raw=`0`
- **PASS** ledger share state today == booking summary (as-of path) · report=`0` raw=`0`
- **PASS** as of 2026-03-31: instalment net dues == ledger rows dated on / before that day · report=`1626025600` raw=`1626025600`
- **PASS** as of 2026-03-31 instalment net + other-charge net == carried from before at 2026-04-01 · report=`1742802400` raw=`1742802400`
- **PASS** Σ project subtotals == total dues · report=`6026435200` raw=`6026435200`
- **PASS** Σ tower subtotals == project subtotal · report=`2` raw=`2`
- **PASS** formula bridge: total due == Overdue & ageing total due · report=`6175805100` raw=`6175805100`
- **PASS** Customer status bridge line == Bills vs Collection · report=`42582153500` raw=`42582153500`

## customer-ageing — DONE
- **PASS** Σ bands == Σ total due · report=`6175805100` raw=`6175805100`
- **PASS** Σ total due == Σ outstanding (definitions) of live bookings · report=`6175805100` raw=`6175805100`
- **PASS** rows == live bookings with dues · report=`48` raw=`48`
- **PASS** Σ total due == Outstanding & ageing report total · report=`6175805100` raw=`6175805100`

## advance-holders — DONE
- **PASS** Σ advance == Σ booking advance (definitions) · report=`213046800` raw=`213046800`

## call-list — DONE
- **PASS** Σ due == ageing Σ total due · report=`6175805100` raw=`6175805100`
- **PASS** Σ overdue == ageing Σ overdue · report=`2521125200` raw=`2521125200`
- **PASS** sorted oldest first · report=`True` raw=`True`

## kyc-pending — DONE
- **PASS** agreement pending == live bookings without signed agreement · report=`0` raw=`0`

## payment-behaviour — DONE
- **PASS** customers == customers with live bookings · report=`83` raw=`83`
- **PASS** on time ≤ bills due on every row · report=`True` raw=`True`

## customer-directory — DONE
- **PASS** rows == customers (not deleted) · report=`89` raw=`89`

## cancelled-customers — DONE
- **PASS** Σ refund payable == Σ cancellation refund · report=`46541700` raw=`46541700`
- **PASS** Σ refund paid == Σ refunds paid on cancelled bookings · report=`46541700` raw=`46541700`

## customer-statement — DONE
- **PASS** bills − received − waived == Σ last running balance · report=`276855200` raw=`276855200`
- **PASS** Σ bills == Σ booking Udhar · report=`279375200` raw=`279375200`

## collections — DONE
- **PASS** new sheet == collections-v2 (group_by=month): 7 money totals · report=`{'cash_paise': 10647697900, 'account_paise': 9811834800, 'ot` raw=`{'cash_paise': 10647697900, 'account_paise': 9811834800, 'ot`
- **PASS** new sheet == collections-v2 (group_by=receipt): 7 money totals · report=`{'cash_paise': 10647697900, 'account_paise': 9811834800, 'ot` raw=`{'cash_paise': 10647697900, 'account_paise': 9811834800, 'ot`
- **PASS** period 2026-04-01…2026-09-30 == existing report same period · report=`14897956700` raw=`14897956700`
- **PASS** identity: bank modes + cash mode == Collections · report=`20656593500` raw=`20656593500`
- **PASS** cheques in hand line == Bank-wise cheques in hand · report=`4000000` raw=`4000000`

## day-book — DONE
- **PASS** new sheet == roznamcha-summary (group_by=month): 5 money totals · report=`{'cash_in_paise': 10647697900, 'bank_in_paise': 10008895600,` raw=`{'cash_in_paise': 10647697900, 'bank_in_paise': 10008895600,`
- **PASS** new sheet == roznamcha-summary (group_by=day): 5 money totals · report=`{'cash_in_paise': 10647697900, 'bank_in_paise': 10008895600,` raw=`{'cash_in_paise': 10647697900, 'bank_in_paise': 10008895600,`

## bills-vs-collection — DONE
- **PASS** new sheet == demand-vs-collection: 5 money totals · report=`{'cash_demand_paise': 19257606200, 'account_demand_paise': 2` raw=`{'cash_demand_paise': 19257606200, 'account_demand_paise': 2`
- **PASS** default bill raised == Customer status bills raised · report=`42582153500` raw=`42582153500`
- **PASS** default view has no cancelled bookings · report=`0` raw=`0`

## outstanding — DONE
- **PASS** new sheet == outstanding-v2 (group_by=project): 7 money totals · report=`{'udhar_paise': 43245079500, 'jama_paise': 37277795200, 'wai` raw=`{'udhar_paise': 43245079500, 'jama_paise': 37277795200, 'wai`
- **PASS** new sheet == outstanding-v2 (group_by=booking): 7 money totals · report=`{'udhar_paise': 43245079500, 'jama_paise': 37277795200, 'wai` raw=`{'udhar_paise': 43245079500, 'jama_paise': 37277795200, 'wai`
- **PASS** filtered by one project == existing report filtered the same way · report=`92535000` raw=`92535000`

## waivers — DONE
- **PASS** new sheet == waiver-register: 2 money totals · report=`{'amount_paise': 6200000, 'gst_paise': 26000}` raw=`{'amount_paise': 6200000, 'gst_paise': 26000}`

## booking-register — DONE
- **PASS** Σ agreement value (Active + Completed) == bookings collection · report=`57189460000` raw=`57189460000`

## sales-summary — DONE
- **PASS** Σ bookings this FY == booking register (not cancelled) this FY · report=`29` raw=`29`
- **PASS** Σ agreement value this FY == booking register this FY · report=`19182880000` raw=`19182880000`

## discount-register — DONE
- **PASS** Σ discount (all dates) == existing Discount register · report=`395100000` raw=`395100000`
- **PASS** Σ discount (all dates) == booking register discount (Active + Completed) · report=`395100000` raw=`395100000`

## plan-position — DONE
- **PASS** Σ bills raised == Customer status · report=`42582153500` raw=`42582153500`
- **PASS** Σ received == Customer status Account + Cash received · report=`36764765100` raw=`36764765100`

## agreements — DONE
- **PASS** signed + pending == live bookings · report=`83` raw=`83`
- **PASS** signed == live bookings with an accepted plan · report=`83` raw=`83`

## transfers — DONE
- **PASS** changes == transfers + revisions + price events on bookings + plan changes in audit log (bookings that exist) · report=`7` raw=`7`

## realised-rate — DONE
- **PASS** Σ agreement value == Plan & stage position · report=`57189460000` raw=`57189460000`
- **PASS** Σ list − Σ agreement == Σ discount · report=`395100000` raw=`395100000`

## booking-health — DONE
- **PASS** Σ overdue == Customer status overdue · report=`2521125200` raw=`2521125200`
- **PASS** Σ total due == Customer status total due · report=`6175805100` raw=`6175805100`
- **PASS** healthy + watch + at risk == live bookings · report=`83` raw=`83`

## project-statement — DONE
- **PASS** SGH Σ bill raised == existing Project statement · report=`29960042000` raw=`29960042000`
- **PASS** SGH Σ received == existing Project statement · report=`24085292700` raw=`24085292700`
- **PASS** SGH Σ balance signed == existing Project statement · report=`-5870223300` raw=`-5870223300`

## inventory-status — DONE
- **PASS** Available flats (real layer) == existing Inventory control · report=`99` raw=`99`
- **PASS** Hold flats (real layer) == existing Inventory control · report=`3` raw=`3`
- **PASS** Blocked flats (real layer) == existing Inventory control · report=`1` raw=`1`
- **PASS** Booked flats (real layer) == existing Inventory control · report=`82` raw=`82`
- **PASS** Sold flats (real layer) == existing Inventory control · report=`1` raw=`1`
- **PASS** Available flats for a display-layer viewer == shown-as available in Inventory control · report=`99` raw=`99`
- **PASS** Hold flats for a display-layer viewer == shown-as hold in Inventory control · report=`3` raw=`3`
- **PASS** Sold flats for a display-layer viewer == shown-as sold in Inventory control · report=`84` raw=`84`
- **PASS** display-layer viewer sees no Booked / Blocked · report=`0` raw=`0`
- **PASS** Available flats for Sales (display layer) == shown-as available in Inventory control · report=`99` raw=`99`
- **PASS** Hold flats for Sales (display layer) == shown-as hold in Inventory control · report=`3` raw=`3`
- **PASS** Sold flats for Sales (display layer) == shown-as sold in Inventory control · report=`84` raw=`84`

## stacking-plan — DONE
- **PASS** cells == flats in Inventory status · report=`186` raw=`186`

## price-list — DONE
- **PASS** Σ list price of available flats == existing Inventory available value · report=`59780760000` raw=`59780760000`
- **PASS** unsold == available + hold in Inventory status · report=`102` raw=`102`

## hold-register — DONE
- **PASS** active holds == flats on Hold in the flats master · report=`3` raw=`3`
- **PASS** holds == existing Hold register active holds · report=`3` raw=`3`
- **PASS** lapsing within 48 h == existing Hold register expiring · report=`1` raw=`1`

## landowner — DONE
- **PASS** landowner units == existing Landowner share · report=`0` raw=`0`
- **PASS** masked units == existing Masked inventory · report=`0` raw=`0`

## parking — DONE
- **PASS** Allotted slots == parking slots master · report=`39` raw=`39`
- **PASS** Attached slots == parking slots master · report=`1` raw=`1`
- **PASS** Available slots == parking slots master · report=`92` raw=`92`

## stage-bills — DONE
- **PASS** Σ bills raised == Customer status · report=`42582153500` raw=`42582153500`
- **PASS** Σ received == Customer status Account + Cash · report=`36764765100` raw=`36764765100`
- **PASS** Σ instalment dues == Customer status · report=`6026435200` raw=`6026435200`

## sales-velocity — DONE
- **PASS** Σ unsold == Inventory status available + hold · report=`102` raw=`102`
- **PASS** Σ booked in the last 12 months == booking register same window · report=`48` raw=`48`

## lead-funnel — DONE
- **PASS** New (this FY) == existing Sales & leads funnel · report=`8` raw=`8`
- **PASS** Contacted (this FY) == existing Sales & leads funnel · report=`6` raw=`6`
- **PASS** Site Visit Scheduled (this FY) == existing Sales & leads funnel · report=`6` raw=`6`
- **PASS** Site Visit Done (this FY) == existing Sales & leads funnel · report=`1` raw=`1`
- **PASS** Negotiation (this FY) == existing Sales & leads funnel · report=`4` raw=`4`
- **PASS** Converted (this FY) == existing Sales & leads funnel · report=`25` raw=`25`
- **PASS** Lost (this FY) == existing Sales & leads funnel · report=`5` raw=`5`
- **PASS** Σ leads (this FY) == existing Sales & leads · report=`55` raw=`55`

## source-performance — DONE
- **PASS** Website leads / converted == existing Sales & leads · report=`(12, 3)` raw=`(12, 3)`
- **PASS** Brochure leads / converted == existing Sales & leads · report=`(10, 6)` raw=`(10, 6)`
- **PASS** Referral leads / converted == existing Sales & leads · report=`(8, 3)` raw=`(8, 3)`
- **PASS** Walk-in leads / converted == existing Sales & leads · report=`(12, 8)` raw=`(12, 8)`
- **PASS** Broker leads / converted == existing Sales & leads · report=`(9, 5)` raw=`(9, 5)`
- **PASS** Campaign leads / converted == existing Sales & leads · report=`(4, 0)` raw=`(4, 0)`

## lead-register — DONE
- **PASS** leads == leads master (live) · report=`127` raw=`127`

## follow-ups — DONE
- **PASS** overdue == existing Sales & leads follow-ups overdue (all dates) · report=`1` raw=`1`
- **PASS** R0 overdue / today / upcoming == raw leads (one definition) · report=`{'Overdue': 1, 'Today': 0, 'Upcoming': 0}` raw=`{'Overdue': 1, 'Today': 0, 'Upcoming': 0}`
- **PASS** R0 Home follow-ups due == overdue + today · report=`1` raw=`1`

## visit-register — DONE
- **PASS** completed / no-show / cancelled (this FY) == existing Site visit conversion · report=`(25, 1, 1)` raw=`(25, 1, 1)`
- **PASS** visits (this FY) == existing scheduled · report=`28` raw=`28`
- **PASS** booked after visit (this FY) == existing converted · report=`24` raw=`24`

## visit-conversion — DONE
- **PASS** scheduled / completed / booked == existing Site visit conversion · report=`(28, 25, 24)` raw=`(28, 25, 24)`

## lost-leads — DONE
- **PASS** lost == leads master status Lost · report=`9` raw=`9`

## response-time — DONE
- **PASS** responded + not yet == leads this FY (Lead funnel) · report=`55` raw=`55`
- **PASS** average first response (this FY) == existing Sales & leads avg_response_hours · report=`140.5` raw=`140.5`

## lead-ageing — DONE
- **PASS** open leads == leads master open stages · report=`35` raw=`35`

## team-pipeline — DONE
- **PASS** Σ open == Lead ageing open leads · report=`35` raw=`35`
- **PASS** Σ follow-ups overdue == Follow-ups overdue · report=`1` raw=`1`

**221/221 PASS**
