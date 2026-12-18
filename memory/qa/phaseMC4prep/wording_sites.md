# MC4 prep: P5 / Cash / Counter / KKT wording sites, by screen (read-only)

Scan of today's code (`\bP5\b|\bCash\b|\bCounter\b|\bKKT\b`, tests/tools excluded): **609 hits** in 130 files; **478 the user can see or that are stored codes** (shown 351, value 127); identifier 19; comment 112.
MC0 map had 366 sites (P5 / Counter / KKT only); 359 re-found, 7 moved or gone (listed at the end). Terms: P5 340, Cash 204, KKT 63, Counter 2.

Kinds: **shown** = a string or JSX text a person sees (MC4 maps it); **value** = a string that is exactly the term, usually a stored code (`payment_category: "Cash"`) — the code stays, its *display* is mapped; **identifier** / **comment** = never shown (listed in the JSON only).

## Summary by screen (shown + value / all)

| Screen | Shown | Value | All | Terms |
|---|---|---|---|---|
| Reports · classic (v3) | 43 | 10 | 56 | Cash 52, P5 4 |
| Demo data (seed) | 14 | 21 | 35 | KKT 19, Cash 16 |
| Reports · universal books (PDF / Excel) | 29 | 4 | 35 | P5 31, Cash 4 |
| Reports · powerful (FIN / CUS / …) + their exports | 17 | 14 | 43 | P5 30, Cash 7, KKT 6 |
| Screen · Reports | 24 | 0 | 24 | P5 23, Cash 1 |
| API · payments | 6 | 16 | 24 | Cash 16, P5 8 |
| API · reports_i | 20 | 2 | 27 | Cash 23, Counter 2, P5 2 |
| Component · booking | 21 | 0 | 23 | P5 22, Cash 1 |
| Screen · Roznamcha | 21 | 0 | 26 | P5 26 |
| PDF · builders | 13 | 3 | 19 | KKT 8, Cash 8, P5 3 |
| PDF · receipts / letters (elite) | 12 | 0 | 13 | P5 11, KKT 2 |
| Service · p5_label | 11 | 1 | 13 | P5 13 |
| Component · v2 | 4 | 7 | 11 | Cash 7, P5 4 |
| PDF · agreement | 10 | 1 | 23 | P5 23 |
| Component · common | 8 | 2 | 12 | P5 9, Cash 3 |
| API · access_sections | 9 | 0 | 9 | P5 8, Cash 1 |
| Component · common/booking-ops | 8 | 0 | 8 | P5 8 |
| Service · ledger | 1 | 7 | 8 | Cash 7, P5 1 |
| Screen · BookingWizard | 7 | 0 | 8 | P5 8 |
| API · reports | 4 | 2 | 7 | Cash 7 |
| Service · money_ops | 1 | 5 | 9 | Cash 6, P5 3 |
| Component · universal | 5 | 0 | 5 | P5 5 |
| Screen · Fin1 | 1 | 4 | 5 | P5 5 |
| Backend · build_docs_pdf.py | 2 | 2 | 4 | KKT 4 |
| Screen · BookingDetail | 4 | 0 | 6 | P5 4, Cash 2 |
| Service · history | 1 | 3 | 10 | P5 7, Cash 3 |
| Service · waivers | 1 | 3 | 5 | Cash 5 |
| API · roznamcha | 2 | 1 | 3 | Cash 3 |
| Frontend shared · format.js | 2 | 1 | 3 | P5 2, Cash 1 |
| Screen · AgreementDesk | 3 | 0 | 3 | P5 3 |
| Screen · Cus1 | 2 | 1 | 3 | P5 3 |
| Screen · Demands | 3 | 0 | 3 | P5 3 |
| Screen · Prj | 1 | 2 | 3 | P5 3 |
| Service · price_model | 3 | 0 | 8 | P5 8 |
| API · bookings | 2 | 0 | 4 | P5 3, Cash 1 |
| API · history | 2 | 0 | 2 | KKT 2 |
| API · home | 0 | 2 | 2 | Cash 2 |
| API · portal | 1 | 1 | 3 | P5 2, Cash 1 |
| API · waivers | 2 | 0 | 2 | Cash 2 |
| Backend · server.py | 2 | 0 | 2 | KKT 2 |
| Component · home | 2 | 0 | 2 | P5 2 |
| Screen · Fin2 | 2 | 0 | 2 | P5 2 |
| Screen · PrintDocument | 2 | 0 | 2 | KKT 2 |
| Screen · Settings | 2 | 0 | 2 | P5 2 |
| Service · allocation | 0 | 2 | 5 | Cash 3, P5 2 |
| Service · definitions | 1 | 1 | 7 | Cash 7 |
| Service · doc_series | 1 | 1 | 4 | P5 3, KKT 1 |
| Service · integrity | 0 | 2 | 2 | Cash 2 |
| Service · ledgers | 0 | 2 | 3 | Cash 3 |
| API · auth | 0 | 1 | 1 | KKT 1 |
| API · cms | 1 | 0 | 2 | KKT 2 |
| API · elite_docs | 1 | 0 | 1 | P5 1 |
| API · powerful | 1 | 0 | 6 | P5 6 |
| API · reports_v3 | 1 | 0 | 3 | P5 2, Cash 1 |
| API · visits | 1 | 0 | 1 | KKT 1 |
| Backend · migrate_phase_g.py | 0 | 1 | 1 | Cash 1 |
| Backend · permissions.py | 1 | 0 | 1 | Cash 1 |
| Component · customer | 1 | 0 | 1 | KKT 1 |
| Component · elite | 1 | 0 | 1 | KKT 1 |
| Component · layout | 1 | 0 | 1 | KKT 1 |
| Component · project | 1 | 0 | 2 | P5 2 |
| Frontend shared · reportsMeta.js | 1 | 0 | 1 | P5 1 |
| Screen · Customer360 | 1 | 0 | 1 | P5 1 |
| Screen · Definitions | 1 | 0 | 1 | KKT 1 |
| Screen · Login | 1 | 0 | 1 | KKT 1 |
| Screen · Payments | 1 | 0 | 1 | P5 1 |
| Screen · ProjectWorkspace | 1 | 0 | 1 | P5 1 |
| Service · billing_rule | 1 | 0 | 8 | P5 8 |
| Service · company_home | 1 | 0 | 3 | KKT 3 |
| Service · hard_purge | 1 | 0 | 1 | KKT 1 |
| Service · trends | 0 | 1 | 1 | Cash 1 |
| Service · validators | 0 | 1 | 1 | Cash 1 |
| API · agreement | 0 | 0 | 1 | P5 1 |
| API · masters_plus | 0 | 0 | 1 | P5 1 |
| API · project_loans | 0 | 0 | 1 | P5 1 |
| API · public | 0 | 0 | 1 | KKT 1 |
| Backend · deps.py | 0 | 0 | 2 | P5 2 |
| Backend · event_registry.py | 0 | 0 | 2 | P5 2 |
| Backend · report_codes.py | 0 | 0 | 2 | P5 2 |
| Component · common/construction | 0 | 0 | 1 | P5 1 |
| Screen · PaymentPlanForm | 0 | 0 | 1 | P5 1 |
| Screen · PowerfulReports | 0 | 0 | 1 | P5 1 |
| Screen · ProjectLoans | 0 | 0 | 1 | P5 1 |
| Service · breakdown | 0 | 0 | 1 | Cash 1 |
| Service · cash_position | 0 | 0 | 1 | Cash 1 |
| Service · company_indexes | 0 | 0 | 1 | KKT 1 |
| Service · company_signup | 0 | 0 | 1 | KKT 1 |
| Service · discount | 0 | 0 | 1 | Cash 1 |
| Service · dues_engine | 0 | 0 | 2 | Cash 1, P5 1 |
| Service · invariants | 0 | 0 | 1 | Cash 1 |
| Service · platform | 0 | 0 | 1 | KKT 1 |
| Service · price_booking | 0 | 0 | 2 | P5 2 |
| Service · rbac | 0 | 0 | 1 | P5 1 |
| Service · report_access | 0 | 0 | 4 | P5 4 |

## Sites the user sees (shown / value), by screen

### Reports · classic (v3)
- `backend/reports_v3/bookings.py:178` **Cash** (shown, new): `return f"Total (before GST) {inr(av)} · bills raised {inr(t.get('bills_raised', 0))}{pb} · received (Account + Cash) {inr(t.get('received', 0))}{pr}"`
- `backend/reports_v3/bookings.py:291` **P5** (shown): `f"P5 mode {inr(x.get('cash_agreed_paise', 0))} + Account {inr(x.get('account_agreed_paise', 0))}"`
- `backend/reports_v3/customers.py:285` **Cash** (shown, new): `f"Cash received {inr(t.get('cash_received', 0))} − waived {inr(t.get('waived', 0))}{adv} = dues "`
- `backend/reports_v3/customers.py:287` **Cash** (shown, new): `f"Cash {inr(t.get('cash_dues', 0))}) + other charges due "`
- `backend/reports_v3/customers.py:303` **Cash** (shown, new): `{"label": "Cash received", "value": t.get("cash_received", 0), "tone": "graphite"},`
- `backend/reports_v3/customers.py:306` **Cash** (shown, new): `{"label": "Cash dues", "value": t.get("cash_dues", 0), "tone": "coral-soft"},`
- `backend/reports_v3/customers2.py:44` **Cash** (shown, new): `return f"{b} = dues {inr(t.get('total_due', 0))} (Cash + Account + other charges billed)"`
- `backend/reports_v3/fast.py:107` **Cash** (value, new): `"c": {"$multiply": [_part_sum("Cash"), sign]},`
- `backend/reports_v3/fast.py:151` **Cash** (value, new): `"k": _or("$ibank", _or("$bank_account_name", {"$cond": ["$c", "Cash", "Not recorded"]})),`
- `backend/reports_v3/fast.py:202` **Cash** (value, new): `out["bank"] = x.get("ibank") or x.get("bank_account_name") or ("Cash" if out["cash_paise"] else "Not recorded")`
- `backend/reports_v3/finance.py:25` **Cash** (value, new): `r["bank"] = ins.get("bank") or p.get("bank_account_name") or ("Cash" if r.get("cash_paise") else "Not recorded")`
- `backend/reports_v3/registry.py:56` **Cash** (shown, new): `"tieout": "Σ Account dues + Σ Cash dues = instalment outstanding (Outstanding & ageing, Cash + Account shares)",`
- `backend/reports_v3/registry.py:56` **Cash** (shown, new): `"tieout": "Σ Account dues + Σ Cash dues = instalment outstanding (Outstanding & ageing, Cash + Account shares)",`
- `backend/reports_v3/registry.py:65` **Cash** (shown, new): `{"key": "cash_component", "label": "Cash component", "type": M, "default": True, "width": 12},`
- `backend/reports_v3/registry.py:68` **Cash** (shown, new): `{"key": "cash_received", "label": "Cash received", "type": M, "default": True, "width": 12},`
- `backend/reports_v3/registry.py:70` **Cash** (shown, new): `{"key": "cash_dues", "label": "Cash dues", "type": M, "default": True, "width": 12},`
- `backend/reports_v3/registry.py:259` **Cash** (shown, new): `tieout="Σ bands = Outstanding & ageing total (Cash + Account + billed other charges)",`
- `backend/reports_v3/registry.py:511` **Cash** (shown, new): `("collections", "Collections", "Cash / Account / Other by period, mode and bank", "collections-v2", _C),`
- `backend/reports_v3/registry.py:537` **Cash** (shown, new): `"Cash vs Account split",`
- `backend/reports_v3/registry.py:767` **Cash** (shown, new): `out = [_line("identity", f"Bank-wise {_m(a)} + Cash {_m(b)} = Collections {_m(c)}")]`
- `backend/reports_v3/registry.py:822` **Cash** (shown, new): `"Every receipt in the period — Cash, Account and Other — with reversals.",`
- `backend/reports_v3/registry.py:830` **Cash** (value, new): `("cash_paise", "Cash", "money"),`
- `backend/reports_v3/registry.py:865` **Cash** (value, new): `_multi("share", "Share", "shares", [["cash", "Cash"], ["account", "Account"], ["other", "Other"]]),`
- `backend/reports_v3/registry.py:881` **Cash** (shown, new): `"Cash {cash_paise} + Account {account_paise} + Other {other_paise} = collected {total_paise} (already net of reversals {reversal_paise})"`
- `backend/reports_v3/registry.py:892` **Cash** (value, new): `("cash_paise", "Cash", "graphite"),`
- `backend/reports_v3/registry.py:900` **Cash** (shown, new): `"Cash book by day: opening + in − out = closing.",`
- `backend/reports_v3/registry.py:906` **Cash** (shown, new): `("cash_in_paise", "Cash in", "money"),`
- `backend/reports_v3/registry.py:910` **Cash** (shown, new): `("cash_refund_paise", "Cash refunds", "money"),`
- `backend/reports_v3/registry.py:919` **Cash** (value, new): `_multi("book", "Book", "books", [["cash", "Cash"], ["bank", "Bank"]]),`
- `backend/reports_v3/registry.py:920` **Cash** (shown, new): `_rng("cash_in", "Cash in", "cash_in_paise"),`
- `backend/reports_v3/registry.py:935` **Cash** (shown, new): `"Cash movement",`
- `backend/reports_v3/registry.py:937` **Cash** (shown, new): `("cash_in_paise", "Cash in", "sapphire"),`
- `backend/reports_v3/registry.py:939` **Cash** (shown, new): `("cash_refund_paise", "Cash refunds", "coral"),`
- `backend/reports_v3/registry.py:975` **Cash** (shown, new): `tieout="Bank-wise + Cash = Collections for the period, to the paisa",`
- `backend/reports_v3/registry.py:1032` **Cash** (shown, new): `("cash_demand_paise", "Cash billed", "money"),`
- `backend/reports_v3/registry.py:1063` **Cash** (shown, new): `"Bill raised {demand_paise} (Cash {cash_demand_paise} + Account {account_demand_paise}) · received {collected_paise}"`
- `backend/reports_v3/registry.py:1169` **Cash** (shown, new): `"Cash vs Account split",`
- `backend/reports_v3/registry.py:1175` **Cash** (shown, new): `("cash_agreed_paise", "Cash agreed", "money"),`
- `backend/reports_v3/registry.py:1176` **Cash** (shown, new): `("cash_raised_paise", "Cash raised", "money"),`
- `backend/reports_v3/registry.py:1177` **Cash** (shown, new): `("cash_received_paise", "Cash received", "money"),`
- `backend/reports_v3/registry.py:1178` **Cash** (shown, new): `("cash_balance_paise", "Cash balance", "money"),`
- `backend/reports_v3/registry.py:1183` **Cash** (shown, new): `("cash_share_agreed_pct", "Cash % agreed", "pct", 8),`
- `backend/reports_v3/registry.py:1184` **Cash** (shown, new): `("cash_share_raised_pct", "Cash % raised", "pct", 8),`
- `backend/reports_v3/registry.py:1202` **Cash** (shown, new): `_rng("cash_balance", "Cash balance", "cash_balance_paise"),`
- `backend/reports_v3/registry.py:1223` **Cash** (shown, new): `"Cash raised {cash_raised_paise} − received {cash_received_paise} = {cash_balance_paise} · Account raised "`
- `backend/reports_v3/registry.py:1231` **Cash** (shown, new): `("cash_received_paise", "Cash received", "graphite"),`
- `backend/reports_v3/registry.py:1233` **Cash** (shown, new): `("cash_balance_paise", "Cash balance", "coral-soft"),`
- `backend/reports_v3/registry.py:1248` **Cash** (shown, new): `tieout="Cash + Account received = Customer status received columns",`
- `backend/reports_v3/registry.py:1291` **Cash** (value, new): `("cash_paise", "Cash", "money"),`
- `backend/reports_v3/registry.py:1309` **Cash** (shown, new): `formula=_f("Cash {cash_paise} + Account {account_paise} = expected {expected_paise}"),`
- `backend/reports_v3/registry.py:1311` **Cash** (value, new): `"Still to be billed", [("account_paise", "Account", "sapphire"), ("cash_paise", "Cash", "graphite")]`
- `backend/reports_v3/three.py:10` **P5** (shown): `{"key": "total_p5", "label": "Total P5 mode", "type": "money", "default": True, "width": 12},`
- `backend/reports_v3/three.py:73` **P5** (shown): `f"{inr(t['total_agreement_value'])} · Total P5 mode {inr(t['total_p5'])}",`

### Demo data (seed)
- `backend/seed.py:41` **Cash** (value, new): `("Cash", "CASH", False),`
- `backend/seed.py:104` **KKT** (shown): `{"name": os.environ.get("COMPANY_NAME") or "KKT Constructions", "brand": "KKT", "short_code": "KKT",`
- `backend/seed.py:104` **KKT** (value): `{"name": os.environ.get("COMPANY_NAME") or "KKT Constructions", "brand": "KKT", "short_code": "KKT",`
- `backend/seed.py:104` **KKT** (value): `{"name": os.environ.get("COMPANY_NAME") or "KKT Constructions", "brand": "KKT", "short_code": "KKT",`
- `backend/seed.py:106` **KKT** (value): `"financial_year_start_month": 4, "receipt_prefix": "KKT"},`
- `backend/seed.py:150` **KKT** (shown): `"name": "KKT Constructions",`
- `backend/seed.py:151` **KKT** (value): `"brand": "KKT",`
- `backend/seed.py:152` **KKT** (shown): `"legal_name": "KKT Constructions Pvt. Ltd.",`
- `backend/seed.py:153` **KKT** (value): `"short_code": "KKT",`
- `backend/seed.py:161` **KKT** (value): `"receipt_prefix": "KKT",`
- `backend/seed.py:164` **KKT** (shown): `"account_name": "KKT Constructions Pvt Ltd",`
- `backend/seed.py:297` **KKT** (shown): `"account_name": "KKT Constructions Pvt Ltd",`
- `backend/seed_phase2.py:688` **Cash** (value, new): `("Cash", 800000),`
- `backend/seed_phase2.py:690` **Cash** (value, new): `("Cash", 500000),`
- `backend/seed_phase2.py:691` **Cash** (value, new): `("Cash", 1000000),`
- `backend/seed_phase2.py:693` **Cash** (value, new): `("Cash", 700000),`
- `backend/seed_phase2.py:694` **Cash** (value, new): `("Cash", 2000000),`
- `backend/seed_phase2.py:696` **Cash** (value, new): `("Cash", 1000000),`
- `backend/seed_phase2.py:744` **Cash** (value, new): `[("Cash", 1000000, "CASH"), ("Account", 1200000, "NEFT_RTGS")],`
- `backend/seed_phase2.py:756` **Cash** (value, new): `[("Account", 3000000, "LOAN_DISBURSEMENT"), ("Cash", 600000, "CASH")],`
- `backend/seed_phase2.py:768` **Cash** (value, new): `[("Cash", 1500000, "CASH"), ("Account", 1750000, "NEFT_RTGS")],`
- `backend/seed_phase2.py:781` **Cash** (value, new): `[("Cash", 700000, "CASH"), ("Account", 1000000, "NEFT_RTGS")],`
- `backend/seed_phase2.py:805` **Cash** (value, new): `[("Cash", 260000, "CASH"), ("Account", 500000, "UPI")],`
- `backend/seed_phase2.py:817` **Cash** (value, new): `[("Account", 4500000, "LOAN_DISBURSEMENT"), ("Cash", 3750000, "CASH")],`
- `backend/seed_phase2.py:855` **Cash** (value, new): `p = await pay(bk, bday + timedelta(days=40), 400000, "Cash", "CHEQUE", status="Pending")`
- `backend/seed_phase2.py:867` **Cash** (value, new): `p = await pay(bk, bday + timedelta(days=50), 250000, "Cash", "CASH")`
- `backend/seed_phase2.py:945` **Cash** (shown, new): `"remarks": "Cash deposited at SBI Boring Road",`
- `backend/seed_phase3.py:57` **KKT** (shown): `"brand_name": "KKT Constructions",`
- `backend/seed_phase3.py:86` **KKT** (shown): `"footer_text": "KKT Constructions Pvt. Ltd. is a RERA-registered real estate developer headquartered in Patna, Bihar.",`
- `backend/seed_phase3.py:109` **KKT** (shown): `"seo_title": "KKT Constructions — Premium Apartments & Villas in Patna",`
- `backend/seed_phase3.py:266` **KKT** (shown): `"Civil engineer from NIT Patna, Rajesh founded KKT Constructions in 1998 and has personally overseen every "`
- `backend/seed_phase3.py:297` **KKT** (shown): `"title": "About KKT Constructions",`
- `backend/seed_phase3.py:299` **KKT** (shown): `"## Our story\n\nFounded in 1998 by Rajesh Kumar, KKT Constructions began with a single six-flat "`
- `backend/seed_phase3.py:449` **KKT** (shown): `"terraces.\n\nAt KKT "`
- `backend/seed_phase3.py:540` **KKT** (shown): `"author": "KKT Constructions",`

### Reports · universal books (PDF / Excel)
- `backend/reports_universal/book.py:188` **P5** (shown): `"Receipt no.", "Invoice / P5 receipt", "Status", "Check", "Type", "Source", "Bill no."}  # fmt: skip`
- `backend/reports_universal/book.py:305` **P5** (shown): `"P5 recd",`
- `backend/reports_universal/book.py:431` **P5** (shown): `V.hero("Total P5 mode", V.short(r["total_p5"]), "", 170, 46, 22)]], colWidths=[175, 175, 173])  # fmt: skip`
- `backend/reports_universal/book.py:441` **P5** (shown): `viz = _side(V.mini_donut(r.get("cash_dues") or 0, r.get("account_dues") or 0, "P5 mode", "Account",`
- `backend/reports_universal/book.py:464` **P5** (shown): `st.append(_tbl(["Date", "Method", "Share", "Amount", "Receipt no.", "Invoice / P5 receipt", "Status"],`
- `backend/reports_universal/book.py:617` **P5** (shown): `st += head(k) + [V.hero("Received in the last 12 months", V.short(sum((m.get("P5 mode") or 0) + (m.get("Account") or 0)`
- `backend/reports_universal/book.py:619` **P5** (shown): `_bars_l([m["month"] for m in ms], [[m[n] for m in ms] for n in ("P5 mode", "Account", "Home loan")],`
- `backend/reports_universal/book.py:620` **P5** (shown): `["P5 mode", "Account", "Home loan"]),`
- `backend/reports_universal/book.py:644` **P5** (shown): `"P5 recd", "Account (self)", "Home loan", "Balance due", "Advance"],`
- `backend/reports_universal/book.py:718` **P5** (shown): `XL_CUST = ["Booking", "Customer", "Type", "Tower", "Flat", "Deal value", "Bills raised", "P5 recd", "Account recd",`
- `backend/reports_universal/book.py:815` **P5** (shown): `sheet(name, ["Month", "P5 mode", "Account", "Home loan"],`
- `backend/reports_universal/book.py:816` **P5** (shown): `[[m["month"], m["P5 mode"] / D, m["Account"] / D, m["Home loan"] / D] for m in x["months"]], mcols=(1, 2, 3))  # fmt: skip`
- `backend/reports_universal/engine.py:17` **P5** (shown): `METHOD = {"CASH": "P5 mode", "NEFT_RTGS": "Bank transfer", "UPI": "UPI", "CHEQUE": "Cheque", "DD": "Other",`
- `backend/reports_universal/engine.py:41` **P5** (shown): `("Total deal value", "Total agreement value + Total P5 mode."),`
- `backend/reports_universal/engine.py:43` **P5** (shown): `("Total P5 mode", "The P5 part of the deal (no GST)."),`
- `backend/reports_universal/engine.py:43` **P5** (shown): `("Total P5 mode", "The P5 part of the deal (no GST)."),`
- `backend/reports_universal/engine.py:45` **P5** (shown): `("Received", "Cleared receipts: P5 mode · Account (self) · Home-loan disbursement."),`
- `backend/reports_universal/engine.py:230` **Cash** (value): `(w.get("target_label") or "").replace(" share", "").replace("Cash", "P5 mode"), "amount": s["amount_paise"],`
- `backend/reports_universal/engine.py:230` **P5** (shown): `(w.get("target_label") or "").replace(" share", "").replace("Cash", "P5 mode"), "amount": s["amount_paise"],`
- `backend/reports_universal/engine.py:246` **P5** (shown): `"share": "P5 mode" if p.get("payment_category") == "Cash" else "Account", "amount": p["amount_paise"],`
- `backend/reports_universal/engine.py:246` **Cash** (value): `"share": "P5 mode" if p.get("payment_category") == "Cash" else "Account", "amount": p["amount_paise"],`
- `backend/reports_universal/engine.py:406` **P5** (shown): `m = defaultdict(lambda: {"P5 mode": 0, "Account": 0, "Home loan": 0})`
- `backend/reports_universal/engine.py:412` **P5** (shown): `else "P5 mode"`
- `backend/reports_universal/engine.py:413` **Cash** (value, new): `if p.get("payment_category") == "Cash"`
- `backend/reports_universal/views.py:49` **P5** (shown): `{"key": "total_p5", "label": "Total P5 mode", "value": t["total_p5"], "kind": "money"},`
- `backend/reports_universal/views.py:58` **P5** (shown): `{"key": "cash_received", "label": "Received · P5 mode", "value": t["cash_received"], "kind": "money"},`
- `backend/reports_universal/views.py:75` **Cash** (value, new): `pays_p5 = sum(p["amount_paise"] for p in ds["pays"] if p.get("payment_category") == "Cash")`
- `backend/reports_universal/views.py:94` **P5** (shown): `out.append(("Received P5 mode = Σ cleared P5 receipts", t["cash_received"], pays_p5 - _waived_p5(ds)))`
- `backend/reports_universal/views.py:94` **P5** (shown): `out.append(("Received P5 mode = Σ cleared P5 receipts", t["cash_received"], pays_p5 - _waived_p5(ds)))`
- `backend/reports_universal/views.py:154` **P5** (shown): `{"source": "Customers · P5 mode", "value": lines["Regular"]["cash_received"]},`
- `backend/reports_universal/views.py:224` **P5** (shown): `{"P5 mode": 0, "Account": 0, "Home loan": 0},`
- `backend/reports_universal/views.py:230` **P5** (shown): `out["cash_received"].append(run["P5 mode"])`
- `backend/reports_universal/views.py:348` **P5** (shown): `METHOD_ORDER = ["P5 mode", "Bank transfer", "UPI", "Cheque", "Home loan", "Other"]`

### Reports · powerful (FIN / CUS / …) + their exports
- `backend/reports_powerful/base.py:137` **Cash** (value, new): `if c in ("Cash", "Account"):`
- `backend/reports_powerful/base.py:144` **Cash** (value, new): `s[{"Cash": "cash", "Account": "account"}.get(c, "other") + "_waived_paise"] += j - u`
- `backend/reports_powerful/cus1.py:16` **P5** (shown): `("Three totals", "Total deal value, Agreement value (Account + GST) and P5 mode, as on the booking."),`
- `backend/reports_powerful/cus1.py:143` **P5** (value): `"definitions": [{"term": a, "text": b} for a, b in DEFS if p5 or "P5" not in a + b],`
- `backend/reports_powerful/cus1.py:177` **Cash** (value, new): `if e.get("category") == "Cash" or e.get("mode") == "Cash" or e["type"] == "AGREEMENT_CHANGE":`
- `backend/reports_powerful/cus1.py:177` **Cash** (value, new): `if e.get("category") == "Cash" or e.get("mode") == "Cash" or e["type"] == "AGREEMENT_CHANGE":`
- `backend/reports_powerful/cus2.py:106` **Cash** (value, new): `_counts(db.waivers, q \| {"status": "Approved"} \| ({} if p5 else {"target.share": {"$ne": "Cash"}})),`
- `backend/reports_powerful/cus5.py:106` **Cash** (value, new): `if not p5 and (w.get("target") or {}).get("share") == "Cash":`
- `backend/reports_powerful/cus5.py:112` **P5** (value): `"against": w.get("target_label") if p5 else (w.get("target_label") or "").replace("P5", "").strip(),`
- `backend/reports_powerful/export.py:22` **P5** (value): `("account", "Account"), ("p5", "P5"), ("loan", "Home-loan money")],`
- `backend/reports_powerful/export.py:24` **P5** (value): `("in_hand", "Cheques in hand"), ("bounced", "Bounced"), ("loan", "Home-loan money"), ("cash", "P5")],`
- `backend/reports_powerful/export.py:186` **P5** (shown): `("next_account", "Account share"), ("next_p5", "P5 share"), ("agreement_pending", "Agreement pending")],`
- `backend/reports_powerful/export.py:305` **P5** (value): `("p5", "P5", M), ("agreement_pending", "Agreement pending", N)]),`
- `backend/reports_powerful/export.py:397` **KKT** (shown): `foot = f"KKT Powerful Reports · {code} · " + (seal if out.get("ties_ok") else "Tie-out failed ")`
- `backend/reports_powerful/export.py:407` **KKT** (shown): `title=head, author="KKT ERP")  # fmt: skip`
- `backend/reports_powerful/export.py:523` **KKT** (shown): `wb.properties.title, wb.properties.creator = f"{code} · {out['name']}", "KKT ERP"`
- `backend/reports_powerful/export.py:607` **KKT** (shown): `"KKT Powerful Reports · Customers · "`
- `backend/reports_powerful/export.py:621` **KKT** (shown): `title=head, author="KKT ERP")  # fmt: skip`
- `backend/reports_powerful/export.py:646` **P5** (shown): `cols += [] if ao else [("deal_value", "Total deal", M), ("p5_mode", "P5 mode", M)]`
- `backend/reports_powerful/fin1.py:23` **P5** (shown): `("P5 / Account", "The two shares; staff without P5 permission see the Account share only."),`
- `backend/reports_powerful/fin1.py:23` **P5** (shown): `("P5 / Account", "The two shares; staff without P5 permission see the Account share only."),`
- `backend/reports_powerful/fin1.py:169` **P5** (value): `"definitions": [{"term": a, "text": b} for a, b in DEFS if p5 or "P5" not in a + b],`
- `backend/reports_powerful/fin1.py:194` **P5** (shown): `f"P5 is {_pct(t['p5'], t['received'], 0)} of money received; Account is {_pct(t['account'], t['received'], 0)}."`
- `backend/reports_powerful/fin2.py:91` **P5** (shown): `bank = "P5 mode" if cash else (p.get("bank_account_name") or "Unassigned")`
- `backend/reports_powerful/fin2.py:92` **P5** (shown): `mode = "P5 mode" if cash else (p.get("payment_mode_name") or p.get("payment_mode_code") or "—")`
- `backend/reports_powerful/fin2.py:200` **P5** (shown): `for (b, m) in sorted(set(banks) \| {k for k in hand_bank if k[0] != "P5 mode"})`
- `backend/reports_powerful/fin2.py:209` **P5** (shown): `"check": "Σ banks + P5 mode = Collected" if p5 else "Σ banks = Collected",`
- `backend/reports_powerful/fin3.py:39` **P5** (value): `0, ("P5", [(d.get("due_date"), d.get("cash_demand_paise", 0), d) for d in live], out["cash_paise"])`
- `backend/reports_powerful/fin4.py:14` **KKT** (shown): `("Invoice", "The GST tax invoice issued with an Account receipt (series KKT/INV)."),`
- `backend/reports_powerful/prj.py:412` **P5** (shown): `"rule (P5 first, Account overflow, the 10 % cap). Account-only viewers see the Account share."),`
- `backend/reports_powerful/sal.py:329` **Cash** (value, new): `pq["payment_category"] = {"$ne": "Cash"}  # the Account share (+ other charges) only`

### Screen · Reports
- `frontend/src/pages/Reports.jsx:80` **P5** (shown): `collections: "Receipts by period, split across P5 mode, Account and Other-charges ledgers.",`
- `frontend/src/pages/Reports.jsx:155` **P5** (shown): `["P5 mode", m(t.cash_paise)],`
- `frontend/src/pages/Reports.jsx:183` **P5** (shown): `["P5 mode agreed", m(t.cash_agreed_paise), `raised ${m(t.cash_raised_paise)}`],`
- `frontend/src/pages/Reports.jsx:185` **P5** (shown): `"P5 mode balance",`
- `frontend/src/pages/Reports.jsx:196` **P5** (shown): `["Expected P5 mode", m(t.cash_paise)],`
- `frontend/src/pages/Reports.jsx:214` **P5** (shown): `["Opening P5", m(t.opening_paise)],`
- `frontend/src/pages/Reports.jsx:215` **P5** (shown): `["P5 received", m(t.cash_in_paise), `${t.receipts \|\| 0} receipts`],`
- `frontend/src/pages/Reports.jsx:217` **P5** (shown): `["P5 in hand", m(t.closing_paise), undefined, "sage"],`
- `frontend/src/pages/Reports.jsx:296` **P5** (shown): `["P5 mode", inrShort((t.cash_paise \|\| 0) / 100)],`
- `frontend/src/pages/Reports.jsx:432` **P5** (shown): ``P5 mode ${rs(t.cash_paise)} + Account ${rs(t.account_paise)}${t.other_paise ? ` + Other charges ${rs(t.other_paise)}` : ""} =` +`
- `frontend/src/pages/Reports.jsx:441` **P5** (shown): ``P5 mode agreed ${rs(t.cash_agreed_paise)} · raised ${rs(t.cash_raised_paise)} · balance ${rs(t.cash_balance_paise)} — Account agreed` +`
- `frontend/src/pages/Reports.jsx:446` **P5** (shown): ``Instalment bills ${rs(t.demand_paise)} (P5 mode ${rs(t.cash_demand_paise)} + account ${rs(t.account_demand_paise)}) − received` +`
- `frontend/src/pages/Reports.jsx:451` **P5** (shown): ``P5 mode advance ${rs(t.cash_advance_paise)} + account advance ${rs(t.account_advance_paise)} + other charges advance` +`
- `frontend/src/pages/Reports.jsx:476` **P5** (shown): ``Opening P5 ${rs(t.opening_paise)} + P5 received ${rs(t.cash_in_paise)} − P5 paid out ${rs(t.cash_out_paise)} = P5 in hand` +`
- `frontend/src/pages/Reports.jsx:476` **P5** (shown): ``Opening P5 ${rs(t.opening_paise)} + P5 received ${rs(t.cash_in_paise)} − P5 paid out ${rs(t.cash_out_paise)} = P5 in hand` +`
- `frontend/src/pages/Reports.jsx:476` **P5** (shown): ``Opening P5 ${rs(t.opening_paise)} + P5 received ${rs(t.cash_in_paise)} − P5 paid out ${rs(t.cash_out_paise)} = P5 in hand` +`
- `frontend/src/pages/Reports.jsx:476` **P5** (shown): ``Opening P5 ${rs(t.opening_paise)} + P5 received ${rs(t.cash_in_paise)} − P5 paid out ${rs(t.cash_out_paise)} = P5 in hand` +`
- `frontend/src/pages/Reports.jsx:569` **P5** (shown): `"Received = P5 mode + Account (+ Other charges) · cleared instruments only · bounced and reversed excluded",`
- `frontend/src/pages/Reports.jsx:657` **Cash** (shown, new): `Cash: r.cash_paise / 100,`
- `frontend/src/pages/Reports.jsx:661` **P5** (shown): `keys: ["P5 mode", "Account", "Other"],`
- `frontend/src/pages/Reports.jsx:965` **P5** (shown): `{["P5 mode", "Account", "Other charges"].map((m) => (`
- `frontend/src/pages/Reports.jsx:1584` **P5** (shown): `caption: "received (P5 mode + account) · this FY",`
- `frontend/src/pages/Reports.jsx:1588` **P5** (shown): `caption: `P5 mode still due · account ${rs(t.account_balance_paise)} · till today`,`
- `frontend/src/pages/Reports.jsx:1606` **P5** (shown): `caption: "P5 in hand at day end · today",`

### API · payments
- `backend/routers/payments.py:45` **Cash** (value, new): `payment_category: Literal["Cash", "Account"] \| None = None`
- `backend/routers/payments.py:116` **Cash** (value, new): `field = "summary.cash_paid_paise" if cat == "Cash" else "summary.account_paid_paise"`
- `backend/routers/payments.py:158` **Cash** (value, new): `for cat in ("Cash", "Account"):`
- `backend/routers/payments.py:169` **Cash** (value, new): `"summary.paid_paise": parts["Cash"] + parts["Account"],`
- `backend/routers/payments.py:170` **Cash** (value, new): `**({"summary.cash_paid_paise": parts["Cash"]} if parts["Cash"] else {}),`
- `backend/routers/payments.py:170` **Cash** (value, new): `**({"summary.cash_paid_paise": parts["Cash"]} if parts["Cash"] else {}),`
- `backend/routers/payments.py:179` **Cash** (value, new): `{"summary.cash_paid_paise": {"$not": {"$gt": booking["cash_agreed_paise"] - parts["Cash"]}}}`
- `backend/routers/payments.py:180` **Cash** (value, new): `if parts["Cash"]`
- `backend/routers/payments.py:194` **Cash** (value, new): `cat = "Cash" if parts["Cash"] else "Account"`
- `backend/routers/payments.py:194` **Cash** (value, new): `cat = "Cash" if parts["Cash"] else "Account"`
- `backend/routers/payments.py:218` **Cash** (value, new): `await ALLOC.plan(booking, to_paise(body.amount), "Cash" if mode["code"] == "CASH" else "Account")`
- `backend/routers/payments.py:483` **Cash** (value, new): `share = "Cash" if mode["code"] == "CASH" else "Account"  # 3J: the payment method alone decides the share`
- `backend/routers/payments.py:485` **Cash** (value, new): `if body.against == "OTHER_CHARGE" and share == "Cash":`
- `backend/routers/payments.py:488` **P5** (shown): `"A P5 mode receipt can settle only P5 bills — GST and other charges are on the Account side. "`
- `backend/routers/payments.py:488` **P5** (shown): `"A P5 mode receipt can settle only P5 bills — GST and other charges are on the Account side. "`
- `backend/routers/payments.py:495` **P5** (shown): `"A P5 mode receipt can settle only P5 bills."`
- `backend/routers/payments.py:495` **P5** (shown): `"A P5 mode receipt can settle only P5 bills."`
- `backend/routers/payments.py:496` **Cash** (value, new): `if share == "Cash"`
- `backend/routers/payments.py:497` **P5** (shown): `else "Bank, UPI, cheque and loan receipts settle the Account share — pick P5 mode for P5 money.",`
- `backend/routers/payments.py:497` **P5** (shown): `else "Bank, UPI, cheque and loan receipts settle the Account share — pick P5 mode for P5 money.",`
- `backend/routers/payments.py:775` **Cash** (value, new): `if parts["Cash"] or parts["Account"]:`
- `backend/routers/payments.py:776` **Cash** (value, new): `inc = {"summary.cash_paid_paise": -parts["Cash"], "summary.account_paid_paise": -parts["Account"]}`

### API · reports_i
- `backend/routers/reports_i.py:270` **Cash** (value, new): `return {"Cash": "Cash", "Account": "Account"}.get(cat, "Other charges")`
- `backend/routers/reports_i.py:270` **Cash** (value, new): `return {"Cash": "Cash", "Account": "Account"}.get(cat, "Other charges")`
- `backend/routers/reports_i.py:275` **Cash** (shown, new): `"Cash in hand" if r.get("payment_mode_code") == "CASH" else "Unassigned"`
- `backend/routers/reports_i.py:374` **Cash** (shown, new): `("cash_paise", "Cash received", "money"),`
- `backend/routers/reports_i.py:391` **Cash** (shown, new): `"Cash / Account / Other bucket on the reversal date, so Cash + Account + Other = Net received."`
- `backend/routers/reports_i.py:391` **Cash** (shown, new): `"Cash / Account / Other bucket on the reversal date, so Cash + Account + Other = Net received."`
- `backend/routers/reports_i.py:408` **Cash** (shown, new): `{"label": "Cash received", "value_paise": totals["cash_paise"], "kind": "money"},`
- `backend/routers/reports_i.py:608` **Cash** (shown, new): `"Outstanding (due now) = what is still unpaid on each Cash / Account / Other bill; advance held = money paid ahead of "`
- `backend/routers/reports_i.py:729` **P5** (shown): `else ("P5 over" if r["cash_share_raised_pct"] > r["cash_share_agreed_pct"] else "P5 under")`
- `backend/routers/reports_i.py:729` **P5** (shown): `else ("P5 over" if r["cash_share_raised_pct"] > r["cash_share_agreed_pct"] else "P5 under")`
- `backend/routers/reports_i.py:740` **Cash** (shown, new): `("cash_agreed_paise", "Cash agreed", "money"),`
- `backend/routers/reports_i.py:741` **Cash** (shown, new): `("cash_raised_paise", "Cash raised", "money"),`
- `backend/routers/reports_i.py:742` **Cash** (shown, new): `("cash_received_paise", "Cash received", "money"),`
- `backend/routers/reports_i.py:743` **Cash** (shown, new): `("cash_balance_paise", "Cash balance", "money"),`
- `backend/routers/reports_i.py:748` **Cash** (shown, new): `("cash_share_agreed_pct", "Cash % agreed", "pct", 0.7),`
- `backend/routers/reports_i.py:749` **Cash** (shown, new): `("cash_share_raised_pct", "Cash % raised", "pct", 0.7),`
- `backend/routers/reports_i.py:764` **Cash** (shown, new): `"Cash vs Account Split",`
- `backend/routers/reports_i.py:1037` **Cash** (shown, new): `{"label": "Expected Cash", "value_paise": totals["cash_paise"], "kind": "money"},`
- `backend/routers/reports_i.py:1266` **Cash** (shown, new): `("cash_in_paise", "Cash received", "money"),`
- `backend/routers/reports_i.py:1270` **Cash** (shown, new): `("cash_refund_paise", "Cash refunds", "money"),`
- `backend/routers/reports_i.py:1924` **Cash** (shown, new): `("agreed_paise", "Agreed (Cash + Account)", "money"),`
- `backend/routers/reports_i.py:1942` **Cash** (shown, new): `"purpose": "Discount given = list price − agreed price (Cash + Account). A record only — no money effect.",`

### Component · booking
- `frontend/src/components/booking/AgreementCard.jsx:79` **P5** (shown): `Ask for full P5`
- `frontend/src/components/booking/AgreementCard.jsx:99` **P5** (shown): `<Fact label="P5 total" value={r(c.p5_net_paise)} testId="agreement-p5-total" />`
- `frontend/src/components/booking/AgreementCard.jsx:101` **P5** (shown): `label="P5 received (cleared)"`
- `frontend/src/components/booking/AgreementCard.jsx:105` **P5** (shown): `<Fact label="P5 left" value={r(c.p5_left_paise)} testId="agreement-p5-left" strong />`
- `frontend/src/components/booking/AgreementCard.jsx:172` **P5** (shown): `<SheetTitle>Ask for full P5</SheetTitle>`
- `frontend/src/components/booking/AgreementCard.jsx:174` **P5** (shown): `One P5 bill for the P5 not yet billed. No Account bill.`
- `frontend/src/components/booking/AgreementCard.jsx:174` **P5** (shown): `One P5 bill for the P5 not yet billed. No Account bill.`
- `frontend/src/components/booking/AgreementCard.jsx:178` **P5** (shown): `<Fact label="P5 bill" value={r(amount)} testId="ask-full-p5-amount" strong />`
- `frontend/src/components/booking/AgreementCard.jsx:190` **P5** (shown): `Raise P5 bill`
- `frontend/src/components/booking/AgreementCard.jsx:259` **P5** (shown): `? `P5 ${r(c.p5_left_paise)} is still to be received — the agreement can be done only after the full P5 is cleared``
- `frontend/src/components/booking/AgreementCard.jsx:259` **P5** (shown): `? `P5 ${r(c.p5_left_paise)} is still to be received — the agreement can be done only after the full P5 is cleared``
- `frontend/src/components/booking/AgreementCard.jsx:260` **P5** (shown): `: needOverride && "Write why the agreement is done before full P5";`
- `frontend/src/components/booking/AgreementCard.jsx:299` **P5** (shown): `<Fact label="P5 left" value={r(c.p5_left_paise)} testId="form-p5-left" strong />`
- `frontend/src/components/booking/AgreementCard.jsx:310` **P5** (shown): `only after the full P5 is cleared.`
- `frontend/src/components/booking/AgreementCard.jsx:433` **P5** (shown): `<li>P5 bill {r(pre.p5_bill_paise)} — settled from the P5 already paid</li>`
- `frontend/src/components/booking/MoneyStrip.jsx:57` **P5** (shown): `["P5 mode", "cash", s.cash_paid, s.cash_bill_raised],`
- `frontend/src/components/booking/PriceCard3J.jsx:139` **P5** (shown): `? { code: "P5_MISSING", message: "Type the P5 mode amount (0 is allowed)" }`
- `frontend/src/components/booking/PriceCard3J.jsx:258` **P5** (shown): `P5 mode ₹`
- `frontend/src/components/booking/PriceCard3J.jsx:328` **P5** (shown): `["Total P5 mode", res?.total_p5, "price-total-p5"],`
- `frontend/src/components/booking/WaiversPanel.jsx:34` **Cash** (shown, new): `value: "share:Cash",`
- `frontend/src/components/booking/WaiversPanel.jsx:35` **P5** (shown): `label: "P5 mode share",`

### Screen · Roznamcha
- `frontend/src/pages/Roznamcha.jsx:100` **P5** (shown): `toast.success("Opening P5 saved");`
- `frontend/src/pages/Roznamcha.jsx:112` **P5** (shown): `title={undo.kind === "contra" ? "Undo contra entry" : "Undo opening P5"}`
- `frontend/src/pages/Roznamcha.jsx:129` **P5** (shown): `The P5 day book — P5 in, P5 out and what is left in hand, day by day.`
- `frontend/src/pages/Roznamcha.jsx:129` **P5** (shown): `The P5 day book — P5 in, P5 out and what is left in hand, day by day.`
- `frontend/src/pages/Roznamcha.jsx:129` **P5** (shown): `The P5 day book — P5 in, P5 out and what is left in hand, day by day.`
- `frontend/src/pages/Roznamcha.jsx:186` **P5** (shown): `Set opening P5`
- `frontend/src/pages/Roznamcha.jsx:199` **P5** (shown): `deposits + withdrawals − P5 refunds.`
- `frontend/src/pages/Roznamcha.jsx:210` **P5** (shown): `<Field label="Opening P5 ₹" required>`
- `frontend/src/pages/Roznamcha.jsx:250` **P5** (shown): `label="Opening P5"`
- `frontend/src/pages/Roznamcha.jsx:257` **P5** (shown): `label="P5 received"`
- `frontend/src/pages/Roznamcha.jsx:264` **P5** (shown): `label="P5 paid out"`
- `frontend/src/pages/Roznamcha.jsx:271` **P5** (shown): `label="P5 in hand"`
- `frontend/src/pages/Roznamcha.jsx:300` **P5** (shown): `{ value: "WITHDRAWAL", label: "Withdraw P5" },`
- `frontend/src/pages/Roznamcha.jsx:426` **P5** (shown): `? "P5 mode"`
- `frontend/src/pages/Roznamcha.jsx:427` **P5** (shown): `: `${MODE_LABEL[r.mode] \|\| r.mode} · not P5 mode`}`
- `frontend/src/pages/Roznamcha.jsx:457` **P5** (shown): `Receipt reversed · P5 back`
- `frontend/src/pages/Roznamcha.jsx:459` **P5** (shown): `<td className="px-4 py-2 text-txt-secondary">P5 mode</td>`
- `frontend/src/pages/Roznamcha.jsx:478` **P5** (shown): `{c.kind === "DEPOSIT" ? "P5 deposited to" : "P5 withdrawn from"}{" "}`
- `frontend/src/pages/Roznamcha.jsx:478` **P5** (shown): `{c.kind === "DEPOSIT" ? "P5 deposited to" : "P5 withdrawn from"}{" "}`
- `frontend/src/pages/Roznamcha.jsx:519` **P5** (shown): `{o.reverses_id ? "Opening P5 undone" : "Opening P5 set"}`
- `frontend/src/pages/Roznamcha.jsx:519` **P5** (shown): `{o.reverses_id ? "Opening P5 undone" : "Opening P5 set"}`

### PDF · builders
- `backend/services/pdf.py:233` **KKT** (shown): `c.setCreator("KKT ERP")`
- `backend/services/pdf.py:249` **KKT** (shown): `out.add_metadata({"/Producer": "KKT ERP", "/CreationDate": "D:20200101000000Z", "/ModDate": "D:20200101000000Z"})`
- `backend/services/pdf.py:323` **KKT** (value): `author=self.company.get("legal_name") or self.company.get("name", "KKT"),`
- `backend/services/pdf.py:325` **KKT** (shown): `creator="KKT ERP",`
- `backend/services/pdf.py:355` **KKT** (value): `canvas.drawString(x, y - 3 * mm, c.get("legal_name") or c.get("name") or "KKT")`
- `backend/services/pdf.py:418` **KKT** (shown): `or f"{c.get('name', 'KKT')} · Computer-generated document, no signature required unless stamped.",`
- `backend/services/pdf.py:613` **KKT** (shown): `company or {"name": "KKT Constructions"},`
- `backend/services/pdf_builders.py:200` **Cash** (shown, new): `["Cash paid (cum)", "Account paid (cum)", "Cash due", "Account due", "Total due", "Charges due"],`
- `backend/services/pdf_builders.py:200` **Cash** (shown, new): `["Cash paid (cum)", "Account paid (cum)", "Cash due", "Account due", "Total due", "Charges due"],`
- `backend/services/pdf_builders.py:270` **Cash** (shown, new): `["Cash component", _pdf.inr(dm["cash_demand_paise"]), j.get("cash_in_words", "")],`
- `backend/services/pdf_builders.py:278` **Cash** (value, new): `("Cash", _pdf.inr(dm["cash_demand_paise"])),`
- `backend/services/pdf_builders.py:393` **Cash** (shown, new): `["Total (before GST)", "Cash component", "Account component", "Revisions"],`
- `backend/services/pdf_builders.py:415` **Cash** (shown, new): `["#", "Milestone", "Cum %", "Cash demand", "Account demand", "Total", "Due date", "Paid", "Balance", "Status"],`
- `backend/services/pdf_builders.py:506` **Cash** (shown, new): `["Order raised", "Paid", "Cash due", "Account due", "Charges due", "Total due", "Pending cheques"],`
- `backend/services/pdf_builders.py:590` **P5** (shown): `["#", "Stage", "Stage %", "Cum %", "P5 mode", "Account", "Total"],`
- `backend/services/pdf_builders.py:842` **Cash** (shown, new): `("Cash component", _pdf.inr(b["cash_agreed_paise"])),`

### PDF · receipts / letters (elite)
- `backend/services/elite/payment_docs.py:293` **P5** (shown): `("Total P5 mode", tt["total_p5"]),`
- `backend/services/elite/payment_docs.py:321` **P5** (shown): `pg = Page(f"P5 receipt {j['number']['number']}")`
- `backend/services/elite/payment_docs.py:325` **P5** (shown): `"P5 RECEIPT",`
- `backend/services/elite/payment_docs.py:328` **P5** (shown): `[("Payment mode", "P5 mode"), ("Booking", b.get("booking_number", ""))],`
- `backend/services/elite/payment_docs.py:340` **P5** (shown): `p.get("allocations") or [{"name": "P5 payment", "amount_paise": p["amount_paise"], "kind": "FLAT_VALUE"}]`
- `backend/services/elite/payment_docs.py:345` **P5** (shown): `a.get("name") if a.get("kind") != "ADVANCE" else "P5 advance (no open bill)",`
- `backend/services/elite/payment_docs.py:362` **P5** (shown): `("P5 bills raised", s.get("cash_order_raised_paise", 0)),`
- `backend/services/elite/payment_docs.py:363` **P5** (shown): `("P5 received", s.get("cash_paid_paise", 0)),`
- `backend/services/elite/payment_docs.py:364` **P5** (shown): `("P5 balance", s.get("cash_due_paise", 0)),`
- `backend/services/elite/payment_docs.py:376` **P5** (shown): `return render_p5(j), f"P5-receipt-{j['number']['number'].replace('/', '-')}.pdf"`
- `backend/services/elite/style.py:53` **KKT** (shown): `self.c.setAuthor("KKT Constructions")`
- `backend/services/elite/style.py:54` **KKT** (shown): `self.c.setCreator("KKT ERP — Elite")`

### Service · p5_label
- `backend/services/p5_label.py:6` **P5** (shown): `(r"\bcash[ -]+vs\.?[ -]+account\b", "P5 mode vs Account"),`
- `backend/services/p5_label.py:7` **P5** (shown): `(r"\bcash[ -]in[ -]hand\b", "P5 in hand"),`
- `backend/services/p5_label.py:8` **P5** (shown): `(r"\bopening cash\b", "Opening P5"),`
- `backend/services/p5_label.py:9` **P5** (shown): `(r"\bclosing cash\b", "Closing P5"),`
- `backend/services/p5_label.py:10` **P5** (shown): `(r"\bcash (?:day ?book\|book)\b", "P5 day book"),`
- `backend/services/p5_label.py:13` **P5** (shown): `(r"\bnon-cash\b", "non-P5 mode"),`
- `backend/services/p5_label.py:14` **P5** (shown): `(r"\bcash mode\b", "P5 mode"),`
- `backend/services/p5_label.py:15` **P5** (shown): `(r"\bP5 mode mode\b", "P5 mode"),`
- `backend/services/p5_label.py:16` **P5** (shown): `(r"\bcash\b", "P5 mode"),`
- `backend/services/p5_label.py:24` **P5** (value): `if rep[0].isalpha() and rep[0].isupper() != m.group(0)[0].isupper() and not rep.startswith("P5"):`
- `backend/services/p5_label.py:37` **P5** (shown): `return text.replace("P5 mode mode", "P5 mode")`
- `backend/services/p5_label.py:37` **P5** (shown): `return text.replace("P5 mode mode", "P5 mode")`

### Component · v2
- `frontend/src/components/v2/C360Tabs.jsx:194` **P5** (shown): `["P5 mode", s.cash_bill_raised_paise, s.cash_received_paise],`
- `frontend/src/components/v2/CustomerBits.jsx:263` **P5** (shown): `["cash", "P5 mode"],`
- `frontend/src/components/v2/PostPayment.jsx:69` **P5** (shown): `["P5 mode due", value.summary?.cash_due_paise],`
- `frontend/src/components/v2/PostPayment.jsx:167` **Cash** (value, new): `payment_category: "Cash",`
- `frontend/src/components/v2/PostPayment.jsx:230` **Cash** (value, new): `const cat = isCash ? "Cash" : "Account";`
- `frontend/src/components/v2/PostPayment.jsx:234` **Cash** (value, new): `(cat === "Cash" ? s.cash_due : (s.account_due \|\| 0) + (s.other_charges_due \|\| 0)) \|\| 0,`
- `frontend/src/components/v2/PostPayment.jsx:270` **Cash** (value, new): `const agreed = f.payment_category === "Cash" ? booking.cash_agreed : booking.account_agreed,`
- `frontend/src/components/v2/PostPayment.jsx:271` **Cash** (value, new): `received = f.payment_category === "Cash" ? s.cash_paid : s.account_paid;`
- `frontend/src/components/v2/PostPayment.jsx:277` **Cash** (value, new): `due: Math.max(f.payment_category === "Cash" ? s.cash_due : s.account_due, 0),`
- `frontend/src/components/v2/PostPayment.jsx:456` **Cash** (value, new): `value: "Cash",`
- `frontend/src/components/v2/PostPayment.jsx:457` **P5** (shown): `label: "P5 mode",`

### PDF · agreement
- `backend/services/agreement.py:174` **P5** (shown): `raise ApiError(409, "P5 balance was already asked for", "ALREADY_ASKED")`
- `backend/services/agreement.py:178` **P5** (shown): `raise ApiError(409, "All of P5 is already billed", "NOTHING_TO_RAISE")`
- `backend/services/agreement.py:181` **P5** (shown): `out = {"cash_paise": amount, "account_paise": 0, "due_date": due.isoformat(), "name": "P5 balance before agreement"}`
- `backend/services/agreement.py:189` **P5** (shown): `raise ApiError(409, "P5 balance was already asked for", "ALREADY_ASKED")`
- `backend/services/agreement.py:234` **P5** (shown): `f"P5 {fmt_inr(c['p5_left_paise'])} is still to be received — the agreement can be done only after the "`
- `backend/services/agreement.py:235` **P5** (shown): `"full P5 is cleared",`
- `backend/services/agreement.py:275` **P5** (shown): `created.append(await _insert_bill(b, user, "P5 balance at agreement", "p5_balance", p5_bill, 0, due))`
- `backend/services/agreement.py:356` **P5** (shown): `out.append({"tone": "red", "text": f"P5 {fmt_inr(f['p5_left_paise'])} left before agreement"})`
- `backend/services/agreement.py:495` **P5** (value): `("P5", "p5_net_paise"),`
- `backend/services/agreement.py:496` **P5** (shown): `("P5 received", "p5_received_paise"),`
- `backend/services/agreement.py:497` **P5** (shown): `("P5 left", "p5_left_paise"),`

### Component · common
- `frontend/src/components/common/BookingOps.jsx:169` **P5** (shown): `Posts a contra row in the bucket the money came from and a P5-out/bank-out line in the`
- `frontend/src/components/common/CommandPalette.jsx:80` **P5** (shown): `"Report · P5 mode vs Account Split",`
- `frontend/src/components/common/LedgerTable.jsx:23` **P5** (shown): `["cash", "P5 mode"],`
- `frontend/src/components/common/LedgerTable.jsx:69` **Cash** (value, new): `received = r.category === "Cash" ? r.received \|\| 0 : 0;`
- `frontend/src/components/common/PaymentSchedule.jsx:65` **P5** (shown): `<th className="py-1 pr-2 text-right">P5 mode</th>`
- `frontend/src/components/common/PaymentSchedule.jsx:87` **P5** (shown): ``Before agreement: Account stays at ${inr(pctOf(account, 10))} until P5 is fully billed; ` +`
- `frontend/src/components/common/PaymentSchedule.jsx:162` **P5** (shown): `<th className="px-3 py-2 text-right">P5 mode</th>`
- `frontend/src/components/common/RoleWidgets.jsx:150` **Cash** (shown, new): `Cash: r.Cash_paise / 100,`
- `frontend/src/components/common/RoleWidgets.jsx:177` **Cash** (value, new): `<Bar dataKey="Cash" fill="var(--text-1)" radius={[3, 3, 0, 0]} />`
- `frontend/src/components/common/ThreeTotals.jsx:9` **P5** (shown): `["Total P5 mode", t.total_p5_paise, "p5"],`

### API · access_sections
- `backend/routers/access_sections.py:10` **P5** (shown): `("p5_view", "P5 visibility", "Sees P5 figures everywhere: the cash vs account split, P5 shares and P5 words.",`
- `backend/routers/access_sections.py:10` **P5** (shown): `("p5_view", "P5 visibility", "Sees P5 figures everywhere: the cash vs account split, P5 shares and P5 words.",`
- `backend/routers/access_sections.py:10` **P5** (shown): `("p5_view", "P5 visibility", "Sees P5 figures everywhere: the cash vs account split, P5 shares and P5 words.",`
- `backend/routers/access_sections.py:10` **P5** (shown): `("p5_view", "P5 visibility", "Sees P5 figures everywhere: the cash vs account split, P5 shares and P5 words.",`
- `backend/routers/access_sections.py:12` **P5** (shown): `("p5_export", "P5 export", "Downloads the Cash vs account (P5) report.", ["reports.cash_vs_account.export"]),`
- `backend/routers/access_sections.py:12` **Cash** (shown): `("p5_export", "P5 export", "Downloads the Cash vs account (P5) report.", ["reports.cash_vs_account.export"]),`
- `backend/routers/access_sections.py:12` **P5** (shown): `("p5_export", "P5 export", "Downloads the Cash vs account (P5) report.", ["reports.cash_vs_account.export"]),`
- `backend/routers/access_sections.py:30` **P5** (shown): `("Agreement with P5 still due", "Owner or Super Admin only (role-based, not a permission code)."),`
- `backend/routers/access_sections.py:71` **P5** (shown): `return _n(id_, label, note="Needs the Special power: P5 visibility")`

### Component · common/booking-ops
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:84` **P5** (shown): `<Field label="P5 mode %" hint={`current ${curPct}%`}>`
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:95` **P5** (shown): `<Field label="P5 mode amount ₹">`
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:114` **P5** (shown): `? `P5 mode share ${inr(newCash / 100)} is below P5 mode already received ` +`
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:114` **P5** (shown): `? `P5 mode share ${inr(newCash / 100)} is below P5 mode already received ` +`
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:115` **P5** (shown): ``${inr((s.cash_paid_paise \|\| 0) / 100)} — raise P5 mode % to at least ${minPct}%.``
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:118` **P5** (shown): ``${inr((s.account_paid_paise \|\| 0) / 100)} — lower P5 mode % to at most ${maxPct}%.``
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:119` **P5** (shown): `: `New agreement ${inr(newPrice / 100)} → P5 mode ${inr(newCash / 100)} / account ` +`
- `frontend/src/components/common/booking-ops/TransferSteps.jsx:120` **P5** (shown): ``${inr(newAcc / 100)} (received: P5 mode ${inr((s.cash_paid_paise \|\| 0) / 100)}, account ${inr((s.account_paid_paise \|\| 0) / 100)}).`}`

### Service · ledger
- `backend/services/ledger.py:121` **Cash** (value, new): `self.waived = {"Cash": 0, "Account": 0, "Other": 0}`
- `backend/services/ledger.py:135` **Cash** (value, new): `if category == "Cash":`
- `backend/services/ledger.py:226` **Cash** (value, new): `if category == "Cash":`
- `backend/services/ledger.py:376` **Cash** (value, new): `cash_jama_paise=sum(r["jama_paise"] for r in rows if r["category"] == "Cash"),`
- `backend/services/ledger.py:382` **Cash** (value, new): `cash_waived_paise=acc.waived["Cash"],`
- `backend/services/ledger.py:606` **P5** (shown): `("P5 mode", d.get("cash_demand_paise", 0), pp["cash_paid_paise"], pp["cash_open_paise"]),`
- `backend/services/ledger.py:630` **Cash** (value, new): `agreed = booking["cash_agreed_paise"] if cat == "Cash" else booking["account_agreed_paise"]`
- `backend/services/ledger.py:631` **Cash** (value, new): `k = "cash_demand_paise" if cat == "Cash" else "account_demand_paise"`

### Screen · BookingWizard
- `frontend/src/pages/BookingWizard.jsx:303` **P5** (shown): `? "Enter the P5 mode / Account split"`
- `frontend/src/pages/BookingWizard.jsx:321` **P5** (shown): `? "P5 mode + Account must equal the total"`
- `frontend/src/pages/BookingWizard.jsx:777` **P5** (shown): `label="P5 mode share %"`
- `frontend/src/pages/BookingWizard.jsx:779` **P5** (shown): `hint={`Default ${defaultCashPct}% · P5 mode ${inr(cash)} / account ${inr(account)}`}`
- `frontend/src/pages/BookingWizard.jsx:1030` **P5** (shown): `label="P5 mode / Account"`
- `frontend/src/pages/BookingWizard.jsx:1142` **P5** (shown): `? `P5 mode ${inr(shown.cash)} · Account ${inr(shown.account)}``
- `frontend/src/pages/BookingWizard.jsx:1145` **P5** (shown): `warn={shown.total > 0 && !shown.ok ? "P5 mode + Account ≠ total" : null}`

### API · reports
- `backend/routers/reports.py:56` **Cash** (shown, new): `"name": "Cash vs Account Split",`
- `backend/routers/reports.py:612` **Cash** (value, new): `("cash_paise", "Cash", "money"),`
- `backend/routers/reports.py:759` **Cash** (shown, new): `("cash_due_paise", "Cash due", "money"),`
- `backend/routers/reports.py:836` **Cash** (shown, new): `("cash_advance_paise", "Cash advance", "money"),`
- `backend/routers/reports.py:978` **Cash** (shown, new): `("cash_demand_paise", "Cash billed", "money"),`
- `backend/routers/reports.py:1500` **Cash** (value, new): `("cash_paise", "Cash", "money"),`

### Service · money_ops
- `backend/services/money_ops.py:177` **Cash** (value, new): `"split": {"Cash": cash_part, "Account": acc_part, "Other": oc_part},`
- `backend/services/money_ops.py:255` **Cash** (shown, new): `f"Cash in hand on {body['paid_date']} is ₹{avail / 100:,.0f}; refund ₹{rf['amount_paise'] / 100:,.0f} exceeds it — pay by bank "`
- `backend/services/money_ops.py:269` **Cash** (value, new): `"Cash"`
- `backend/services/money_ops.py:270` **Cash** (value, new): `if rf["split"]["Cash"] >= rf["amount_paise"]`
- `backend/services/money_ops.py:289` **Cash** (value, new): `"bucket": "Cash",`
- `backend/services/money_ops.py:290` **Cash** (value, new): `"amount_paise": rf["split"]["Cash"],`

### Component · universal
- `frontend/src/components/universal/Sections.jsx:251` **P5** (shown): `"Received P5",`
- `frontend/src/components/universal/Sections.jsx:254` **P5** (shown): `"Due P5",`
- `frontend/src/components/universal/Sections.jsx:299` **P5** (shown): `"Received P5",`
- `frontend/src/components/universal/Sections.jsx:641` **P5** (shown): `(a, m) => a + (m["P5 mode"] \|\| 0) + (m.Account \|\| 0) + (m["Home loan"] \|\| 0),`
- `frontend/src/components/universal/Sections.jsx:650` **P5** (shown): `keys={["P5 mode", "Account", "Home loan"]}`

### Screen · Fin1
- `frontend/src/pages/powerful/Fin1.jsx:11` **P5** (shown): `["p5acc", "P5 vs Account"],`
- `frontend/src/pages/powerful/Fin1.jsx:38` **P5** (value): `...(ao ? [] : [["P5", inr(t.p5, 1), "ch-p5"]]),`
- `frontend/src/pages/powerful/Fin1.jsx:258` **P5** (value): `{ label: "P5", value: t.p5, color: "#2a2116" },`
- `frontend/src/pages/powerful/Fin1.jsx:273` **P5** (value): `{ label: "P5", color: "#2a2116", values: tw.map((x) => x.p5) },`
- `frontend/src/pages/powerful/Fin1.jsx:280` **P5** (value): `["P5", "#2a2116"],`

### Backend · build_docs_pdf.py
- `backend/docs/build_docs_pdf.py:188` **KKT** (shown, new): `c.drawString(18 * mm, H - 8 * mm, "KKT — Technical & Functional Specification")`
- `backend/docs/build_docs_pdf.py:241` **KKT** (value, new): `c.drawString(18 * mm, H - 95 * mm, "KKT")`
- `backend/docs/build_docs_pdf.py:510` **KKT** (shown, new): `doc = Doc(OUT, pagesize=A4, title="KKT — Technical & Functional Specification", author="KKT")`
- `backend/docs/build_docs_pdf.py:510` **KKT** (value, new): `doc = Doc(OUT, pagesize=A4, title="KKT — Technical & Functional Specification", author="KKT")`

### Screen · BookingDetail
- `frontend/src/pages/BookingDetail.jsx:413` **P5** (shown): `{ l: "P5 mode", r: 1 },`
- `frontend/src/pages/BookingDetail.jsx:554` **P5** (shown): `title="Tax invoice / P5 receipt (new design)"`
- `frontend/src/pages/BookingDetail.jsx:769` **P5** (shown): `<Field label="P5 mode agreed ₹">`
- `frontend/src/pages/BookingDetail.jsx:869` **P5** (shown): `? "A refund record (Pending) is created for Accounts to pay; the payout posts contra ledger rows and a Roznamcha P5 payout."`

### Service · history
- `backend/services/history.py:19` **Cash** (value, new): `{"after.payment_mode_name": "Cash"},`
- `backend/services/history.py:20` **Cash** (value, new): `{"before.payment_mode_name": "Cash"},`
- `backend/services/history.py:24` **Cash** (value, new): `{"after.share": "Cash"},`
- `backend/services/history.py:25` **P5** (shown): `{"record_label": {"$regex": "^P5"}},`

### Service · waivers
- `backend/services/waivers.py:26` **Cash** (value, new): `return max(s.get("cash_due_paise" if target["share"] == "Cash" else "account_due_paise", 0), 0)`
- `backend/services/waivers.py:35` **Cash** (value, new): `if target["kind"] == "share" and target["share"] == "Cash":`
- `backend/services/waivers.py:36` **Cash** (value, new): `return [{"bucket": "Cash", "amount_paise": amount}], {"gst_paise": 0, "text": "Cash share — no GST"}`
- `backend/services/waivers.py:36` **Cash** (shown, new): `return [{"bucket": "Cash", "amount_paise": amount}], {"gst_paise": 0, "text": "Cash share — no GST"}`

### API · roznamcha
- `backend/routers/roznamcha.py:133` **Cash** (value, new): `by_mode, by_cat, by_project = {}, {"Cash": 0, "Account": 0, "Other charges": 0}, {}`
- `backend/routers/roznamcha.py:240` **Cash** (shown, new): `raise ApiError(409, f"Cash in hand on {body.date} is only ₹{available / 100:,.2f}", "INSUFFICIENT_CASH")`
- `backend/routers/roznamcha.py:270` **Cash** (shown, new): `409, f"Cash in hand on {c['date']} is only ₹{available / 100:,.2f} — cannot undo", "INSUFFICIENT_CASH"`

### Frontend shared · format.js
- `frontend/src/lib/format.js:91` **Cash** (value): `export const shareLabel = (c) => (c === "Cash" ? "P5 mode" : c);`
- `frontend/src/lib/format.js:91` **P5** (shown): `export const shareLabel = (c) => (c === "Cash" ? "P5 mode" : c);`
- `frontend/src/lib/format.js:94` **P5** (shown): `CASH: "P5 mode",`

### Screen · AgreementDesk
- `frontend/src/pages/v2/AgreementDesk.jsx:98` **P5** (shown): `{r.status === "Ready for agreement" ? "Agreement done" : "Ask for full P5"}`
- `frontend/src/pages/v2/AgreementDesk.jsx:125` **P5** (shown): `Who is ready to sign, who still has P5 left, and whose Account billing has gone beyond`
- `frontend/src/pages/v2/AgreementDesk.jsx:220` **P5** (shown): `<th className="px-3 py-2 text-right">P5</th>`

### Screen · Cus1
- `frontend/src/pages/powerful/Cus1.jsx:114` **P5** (shown): `<span>P5 mode</span>`
- `frontend/src/pages/powerful/Cus1.jsx:116` **P5** (shown): `<span>P5 received / due</span>`
- `frontend/src/pages/powerful/Cus1.jsx:204` **P5** (value): `...(ao ? [] : [money("p5", "P5")]),`

### Screen · Demands
- `frontend/src/pages/v2/Demands.jsx:350` **P5** (shown): `<option value="cash">P5 mode</option>`
- `frontend/src/pages/v2/Demands.jsx:446` **P5** (shown): `<th className="px-3 py-2 text-right">P5 mode</th>`
- `frontend/src/pages/v2/Demands.jsx:896` **P5** (shown): `placeholder="P5 mode"`

### Screen · Prj
- `frontend/src/pages/powerful/Prj.jsx:311` **P5** (value): `{ label: "P5", color: ROSE, k: "p5" },`
- `frontend/src/pages/powerful/Prj.jsx:354` **P5** (value): `...(ao ? [] : [money("p5", "P5")]),`
- `frontend/src/pages/powerful/Prj.jsx:411` **P5** (shown): `l: ao ? "Account share" : "Account / P5",`

### Service · price_model
- `backend/services/price_model.py:122` **P5** (shown): `raise ApiError(422, "Type the P5 mode amount (0 is allowed)", "P5_MISSING")`
- `backend/services/price_model.py:126` **P5** (shown): `raise ApiError(422, "P5 mode + Account must add up to Total (before GST)", "SPLIT_MISMATCH")`
- `backend/services/price_model.py:128` **P5** (shown): `raise ApiError(422, "P5 mode can't be more than Total (before GST)", "SPLIT_MISMATCH")`

### API · bookings
- `backend/routers/bookings.py:910` **Cash** (shown, new): `f"Cash agreed cannot be below cash already received ({present_money({'x_paise': s.get('cash_paid_paise', 0)})['x']})",`
- `backend/routers/bookings.py:991` **P5** (shown): `raise ApiError(422, "P5 mode + Account must add up to Total (before GST)", "SPLIT_MISMATCH")`

### API · history
- `backend/routers/history.py:283` **KKT** (shown): `foot = f"{len(rows)} rows" + (f" · first {EXPORT_CAP:,} only" if capped else "") + " · KKT ERP"`
- `backend/routers/history.py:319` **KKT** (shown): `title="Global history", author="KKT ERP")  # fmt: skip`

### API · home
- `backend/routers/home.py:48` **Cash** (value, new): `by = {m: {"month": m, "Cash": 0, "Account": 0, "Other": 0} for m in months}`
- `backend/routers/home.py:173` **Cash** (value, new): `spark = {"collections": [by[m]["Cash"] + by[m]["Account"] + by[m]["Other"] for m in months[-8:]]}`

### API · portal
- `backend/routers/portal.py:641` **Cash** (value, new): `if e.get("category") in ("Cash", "Account"):`
- `backend/routers/portal.py:715` **P5** (shown): `"kind": "P5 receipt" if d["series"] == "p5" else "Tax invoice-cum-receipt",`

### API · waivers
- `backend/routers/waivers.py:23` **Cash** (shown, new): `share: str \| None = Field(default=None, pattern="^(Cash\|Account)$")`
- `backend/routers/waivers.py:135` **Cash** (shown, new): `raise ApiError(422, "Pick the Cash share, the Account share or one charge line", "VALIDATION_ERROR")`

### Backend · server.py
- `backend/server.py:613` **KKT** (shown): `"KKT backend serving after %.2fs (uow=%s); background startup tasks running",`
- `backend/server.py:631` **KKT** (shown): `title="KKT Real Estate ERP",`

### Component · home
- `frontend/src/components/home/CommandWidgets.jsx:32` **P5** (shown): `label={k === "cash" ? "P5 mode" : k[0].toUpperCase() + k.slice(1)}`
- `frontend/src/components/home/HomeElite.jsx:66` **P5** (shown): `label: k === "cash" ? "P5 mode" : k,`

### Screen · Fin2
- `frontend/src/pages/powerful/Fin2.jsx:279` **P5** (shown): `{r.account_only ? "Banks = Collected" : "Banks + P5 mode = Collected"}`
- `frontend/src/pages/powerful/Fin2.jsx:287` **P5** (shown): `<small>P5 mode</small>`

### Screen · PrintDocument
- `frontend/src/pages/PrintDocument.jsx:111` **KKT** (shown): `document.title = `${cfg.title}${meta.number ? ` ${meta.number}` : ""} · KKT`;`
- `frontend/src/pages/PrintDocument.jsx:156` **KKT** (shown): `<p className="text-[11px] uppercase tracking-[0.2em] text-gold">KKT · {cfg.title}</p>`

### Screen · Settings
- `frontend/src/pages/Settings.jsx:563` **P5** (shown): `<Field label="P5 receipt number format">`
- `frontend/src/pages/Settings.jsx:566` **P5** (shown): `placeholder="P5/{FY}/{SEQ}"`

### Service · allocation
- `backend/services/allocation.py:32` **Cash** (value, new): `open_p = d["_open_cash"] if bucket == "Cash" else d["_open_account"]`
- `backend/services/allocation.py:92` **Cash** (value, new): `parts = {"Cash": 0, "Account": 0, "lines": {}}`

### Service · definitions
- `backend/services/definitions.py:336` **Cash** (shown, new): `"name": "Cash in hand (Roznamcha)",`
- `backend/services/definitions.py:668` **Cash** (value, new): `SPLIT_KEYS = ("Cash", "Account", "Other")`

### Service · doc_series
- `backend/services/doc_series.py:12` **P5** (shown): `"p5": ("p5_receipt_number_format", "P5/{FY}/{SEQ}"),`
- `backend/services/doc_series.py:51` **KKT** (value): `number = fmt.replace("{PREFIX}", company.get("receipt_prefix") or "KKT").replace("{FY}", fy)`

### Service · integrity
- `backend/services/integrity.py:474` **Cash** (value, new): `cash_paid, acc_paid = agg.get("Cash", 0), agg.get("Account", 0)`
- `backend/services/integrity.py:482` **Cash** (value, new): `if cash_paid > await share_cap(bk, "Cash") or acc_paid > await share_cap(bk, "Account"):`

### Service · ledgers
- `backend/services/ledgers.py:15` **Cash** (value, new): `t in ("PAYMENT", "REVERSAL", "REFUND", "WAIVER", "WAIVER_REVERSAL") and e.get("category") == "Cash"`
- `backend/services/ledgers.py:37` **Cash** (value, new): `udhar, jama = e.get("udhar_cash_paise", 0), (e.get("jama_paise", 0) if e.get("category") == "Cash" else 0)`

### API · auth
- `backend/routers/auth.py:537` **KKT** (value): `uri = pyotp.TOTP(secret).provisioning_uri(name=user["email"], issuer_name=(company or {}).get("brand") or "KKT")`

### API · cms
- `backend/routers/cms.py:45` **KKT** (shown): `"brand_name": "KKT Constructions",`

### API · elite_docs
- `backend/routers/elite_docs.py:13` **P5** (shown): `KIND = {"p5": "P5 receipt", "invoice": "Tax invoice-cum-receipt"}`

### API · powerful
- `backend/routers/powerful.py:309` **P5** (shown): `{"id": m["_id"], "name": "P5 mode" if m["_id"] == fin2.P5_MODE else m["name"]}`

### API · reports_v3
- `backend/routers/reports_v3.py:258` **Cash** (shown, new): `NO_P5_PURPOSE = {"Cash / Account / Other by period, mode and bank": "Account / Other by period, mode and bank"}`

### API · visits
- `backend/routers/visits.py:668` **KKT** (shown): `"PRODID:-//KKT//Site Visits//EN",`

### Backend · migrate_phase_g.py
- `backend/migrate_phase_g.py:87` **Cash** (value, new): `"Cash": min(s.get("cash_paid_paise", 0), c["refund_paise"]),`

### Backend · permissions.py
- `backend/permissions.py:115` **Cash** (shown, new): `("cash_vs_account", "Cash vs account split"),`

### Component · customer
- `frontend/src/components/customer/MemberCard.jsx:19` **KKT** (shown): `<img className="mlogo" src="/brand/kkt_logo_night.png" alt="KKT Constructions" />`

### Component · elite
- `frontend/src/components/elite/index.jsx:146` **KKT** (shown): `alt="KKT Constructions"`

### Component · layout
- `frontend/src/components/layout/AppShell.jsx:591` **KKT** (shown): `<span className="font-display text-xl">KKT · {company?.name \|\| ""}</span>`

### Component · project
- `frontend/src/components/project/ProjectDialog.jsx:224` **P5** (shown): `<Field label="Default P5 mode %">`

### Frontend shared · reportsMeta.js
- `frontend/src/lib/reportsMeta.js:77` **P5** (shown): `{ key: "cash_paise", label: "P5 mode", type: "money" },`

### Screen · Customer360
- `frontend/src/pages/v2/Customer360.jsx:383` **P5** (shown): `hint="P5 mode · Account · Other"`

### Screen · Definitions
- `frontend/src/pages/Definitions.jsx:20` **KKT** (shown): `subtitle="The single source of truth for every money figure in KKT ERP. Read-only — every tile, report and projection imports these."`

### Screen · Login
- `frontend/src/pages/Login.jsx:163` **KKT** (shown): `<p className="e-caps-gold !text-[#d4b477]">KKT Constructions · Patna</p>`

### Screen · Payments
- `frontend/src/pages/v2/Payments.jsx:419` **P5** (shown): `options={["P5 mode", "Account"].map((s) => ({ value: s, label: s }))}`

### Screen · ProjectWorkspace
- `frontend/src/pages/v2/ProjectWorkspace.jsx:287` **P5** (shown): `["Outstanding · P5 mode", o.cash_paise],`

### Service · billing_rule
- `backend/services/billing_rule.py:67` **P5** (shown): `f"Before agreement: Account stays at {inr(cap(booking['account_agreed_paise']))} until P5 is fully billed; "`

### Service · company_home
- `backend/services/company_home.py:40` **KKT** (shown): `"wording_profile": "KKT classic",`

### Service · hard_purge
- `backend/services/hard_purge.py:13` **KKT** (shown): `EXPLICIT = {"customers": {"CUST-2627-0085"}, "bookings": {"BK-2627-0030"}, "payments": {"KKT/2627/00590"},`

### Service · trends
- `backend/services/trends.py:128` **Cash** (value, new): `for c in ("Cash", "Account", "Other"):`

### Service · validators
- `backend/services/validators.py:100` **Cash** (value, new): `"payment_category": {"enum": ["Cash", "Account", None]},`

## MC0 sites moved or gone since the map

- `frontend/src/components/booking/MoneyStrip.jsx:13` `/** Zero in words: "no P5 mode share", "other charges ₹6.4 L unpaid", else "Account ₹1 Cr of ₹1 Cr". */`
- `frontend/src/components/booking/MoneyStrip.jsx:34` `/** REQ-163: exactly four figures — Total (before GST), Billed, Received, Balance — plus one P5 mode · Account · Other split line. */`
- `frontend/src/components/booking/PriceCard3J.jsx:11` `* lines are the flat's saved cost; only the discount, the P5 mode / Account split and the GST settings are editable. */`
- `frontend/src/components/common/EliteDoc.jsx:6` `/** R0: which receipts have an Elite tax invoice / P5 receipt (one batched lookup per list). */`
- `frontend/src/components/elite/index.jsx:140` `/** The owner's KKT logo — night / day variant follows the theme (REQ-185). */`
- `frontend/src/components/universal/Sections.jsx:259` `/** JRN-292: the dues list on screen — who to call, how late, and the P5 / Account split. */`
- `frontend/src/lib/format.js:90` `/** REQ-441: the stored share "Cash" shows as "P5 mode" (labels only). */`
