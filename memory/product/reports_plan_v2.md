# Reports plan v2: 10 sections in two groups. First build: "Powerful" 5 × 5 = 25

Status: DRAFT for owner approval (2026-11-24). **No code until the owner approves.**

## Owner's brief (2026-11-24, literal)
"plan 10 sections of reports: Financials · Customers · Inventories · Stocks · Budgets · Inquiries · Projects and few more … each of these 10 sections will only be divided into 2 major sections: Powerful and Highlighted. Powerful will have financials, customers, inventories, projects and inquiries while Highlighted (or change the name … to Simple Deep Reports) will have other files. Firstly, build the Powerful reports 5 into 5 = 25. The report must not have random things or a heat map … What we need is proper data, proper infographics, and proper understanding. Everything should be exportable in a beautiful way, just like the universe[al]. Similar themes, colours changed … very clear and very powerful. Do not code the reports right now. Firstly, plan the reports in depth and ask permission."

## Facts that shape the plan (from the codebase, 2026-11-24)
- **Data that exists:**
  - projects 4, towers 8, flats 234 (Available 145 · Booked 85 · Hold 2 · Blocked 1 · Sold 1), parking 132
  - customers 84, bookings 88, bills 709, receipts 1,459, ledger 3,031, refunds 3, waivers 6
  - leads 142 (statuses New → Contacted → Visit scheduled → Visit done → Negotiation → Converted / Lost, with lost_reason; sources Walk-in, Broker, Website, Referral, Campaign, Brochure), site visits 87, follow-ups inside each lead
  - construction stages and plans, construction photos, service requests
  - project-loan module (0 records), Family section, GST invoice-cum-receipt and P5 receipt series
- **Does not exist:**
  - no stock / material / PO / GRN / vendor module and no budget / cost-head / expense module, so **Stocks and Budgets need new entry modules before any report**
  - no per-booking home-loan file and no possession / handover (3K not built; home-loan money is seen only through "Loan disbursement" receipts)
  - no campaign cost data, so no cost-per-lead
- **Today's reports:**
  - 50 tiles in 5 segments (Customers, Finance, Bookings, Project & inventory, Leads) on the v3 engine (`reports_v3/registry.py`, with screen + Excel + PDF)
  - the Universal builder with 4 single reports and 5 books (royal PDF)
  - Control room (Activity log, Data quality)

## The 10 sections
| Group | Section | Colour theme | When |
|---|---|---|---|
| **Powerful** | 1 Financials | Emerald & gold | first build |
| **Powerful** | 2 Customers | Sapphire & silver | first build |
| **Powerful** | 3 Inventories | Teal & pearl | first build |
| **Powerful** | 4 Projects | Amethyst & rose-gold | first build |
| **Powerful** | 5 Inquiries | Topaz (amber) & champagne | first build |
| Simple Deep Reports | 6 Stocks | Copper & bronze | needs a new Stocks (material) module first |
| Simple Deep Reports | 7 Budgets | Indigo & silver | needs a new Budgets & expenses module first |
| Simple Deep Reports | 8 Sales & Bookings (proposal) | Rose & gold | later; existing data |
| Simple Deep Reports | 9 Compliance & Audit (proposal: GST, RERA, document series, price changes, activity) | Slate & silver | later; existing data |
| Simple Deep Reports | 10 Team & Activity (proposal) | Jade & pearl | later; existing data |

## Rules for every one of the 25 (no exceptions)
1. **Proper data only:**
   - every figure comes from the same ledger and money model as the screens;
   - money reports print "Ties to ledger ✓";
   - the owner's words (Total deal · Agreement value · P5 mode · Bills raised · Received · Balance due · Advance · Refunds owed);
   - no negative dues; Family on its own lines and pages.
2. **No heat maps and no decoration for its own sake.** The only infographics are KPI cubes / hexagons, bars (single, stacked, grouped), donut, waterfall, funnel, progress bars, timelines and the flat status board (real flats as tiles, not a heat map).
3. **Proper understanding:**
   - each report opens with "What this tells you" and 3–5 plain-English insight sentences (e.g. "Tower B: ₹1.2 Cr due, 60 % of it older than 60 days");
   - definitions at the end;
   - one money scale per view (₹ Cr / ₹ L / exact, switchable).
4. **Same royal design as Universal:**
   - carved-in cubes, the diagonal light ray, three-colour running borders on screen;
   - royal PDF and Excel;
   - each section in its own colour theme (above).
5. **Drill-down:** click any number to see its rows, then the booking or customer or lead.
6. **Filters:** project · tower · date range / as-of · compare period, plus section-specific filters.
7. **Exports:** a royal PDF (cover, contents, page x of y, report code, as-of) and Excel (a header band, frozen headers, totals, filters).
8. **Speed:** ≤ 300 ms on screen with 1,500 bookings. Empty towers and projects collapse into one line.

## The 25 Powerful reports

### 1 Financials (Emerald & gold)
| Code | Report | Answers | Infographics | Table |
|---|---|---|---|---|
| FIN-1 | **Money position** | Where is all our money right now? | A waterfall: Total deal → Bills raised → Received (P5 mode · Account · Home-loan disbursement) → Balance due → Advance. A hexagon cluster. Refunds owed, Family, bank project loan. | Project → tower rows with the same columns |
| FIN-2 | **Collections trend & methods** | How much came in, when and how? | Month / week / day stacked bars (P5 mode vs Account), a method donut (bank transfer, UPI, cheque, loan disbursement), this period vs last | Receipt list with official numbers (P5/… · KKT/INV/…) |
| FIN-3 | **Dues & ageing** | Who owes what, and for how long? | Age-band stacked bar (0–30 · 31–60 · 61–90 · 90+ days) split P5 / Account; a top-20 bar list | Customer rows: due, oldest bill age, last payment, next due, phone, agreement status |
| FIN-4 | **GST register** | What GST did we bill and collect, by rate and month? | Month bars of taxable value and GST, a rate donut (1 % / 5 % / other), CGST · SGST split | Invoice-wise register (series, date, customer, taxable, CGST, SGST, total); series continuity with any voids or skips listed |
| FIN-5 | **Cash-flow forecast (12 months)** | What money should come in over the next 12 months? | 12 month bars: already billed and due vs expected from upcoming stages; P5 / Account; project-loan repayments shown as outflow | Month × project table; the stages expected |

### 2 Customers (Sapphire & silver)
| Code | Report | Answers | Infographics | Table |
|---|---|---|---|---|
| CUS-1 | **Customer statement book** | Everything about one customer, or all of them, on one page each | Per-customer cubes: three totals, received, due; a payment-plan progress bar | Bills, receipts, balance per share (P5 / Account), agreement status; Regular first, then Family |
| CUS-2 | **Payment behaviour scorecard** | Who pays on time and who doesn't? | Score bands A–E bar, on-time % ring, top / bottom 10 bars | Customer: on-time %, average days late, last payment, reminders sent, score |
| CUS-3 | **Agreement & KYC readiness** | Who is ready for the agreement, and what is missing? | An agreement pipeline bar (P5 due · Ready · Signed · Registered · Billing beyond 10 % without agreement), completeness rings | Booking: P5 total / received / left, KYC and documents missing, days in status |
| CUS-4 | **Today's call list** | Whom should we call today, and about what? | Priority-band cubes (Call now · This week · Watch), promised vs missed | Ranked customers: due, age, promise date, last contact, phone, owner |
| CUS-5 | **Cancellations, transfers & refunds** | What did we lose or move, and what do we still owe back? | Bars by reason and by month; refunds owed vs paid | Booking: date, reason, deal, received, forfeited, refund owed / paid |

### 3 Inventories (Teal & pearl)
| Code | Report | Answers | Infographics | Table |
|---|---|---|---|---|
| INV-1 | **Flat status board** | What is sold, held and free, flat by flat? | Every flat as a tile by tower → floor in status colour (Available · Hold · Booked · Sold · Blocked · Landowner), plus a donut and counts | Tower × status counts and % |
| INV-2 | **Unsold stock value** | What is the unsold stock worth? | Value bars by project / tower / BHK / floor band / facing, cubes for count, sq ft and ₹ | Available flats: type, area, current price, days unsold |
| INV-3 | **BHK & size mix with rate realisation** | Which flat types sell, and at what rate? | Grouped bars sold vs unsold per type; realised rate vs list rate per type | Type rows: units, sold, area sold, average realised rate, discount |
| INV-4 | **Holds, blocks & landowner units** | Which flats are out of sale, and until when? | Hold-expiry timeline bars, cubes | Flat, held by, since, expires, reason; landowner / masked units |
| INV-5 | **Parking & add-ons** | Parking and extras: allotted, free, value | Bars by parking type, allotted vs free | Slot, type, tower, allotted to, value |

### 4 Projects (Amethyst & rose-gold)
| Code | Report | Answers | Infographics | Table |
|---|---|---|---|---|
| PRJ-1 | **Project snapshot (one page each)** | How is this project doing, in one look? | Cubes: units sold %, ₹ sold, collected %, due, construction %, next stage | The top 5 facts needing action |
| PRJ-2 | **Construction vs billing** | Have we billed every completed stage? | Per-tower dual progress bars (construction % vs billed %) | Stage rows: completed on, billed ₹, unbilled completed stages |
| PRJ-3 | **Next demands forecast** | When each next stage completes, how much gets billed? | Per-tower stage timeline, stacked bars of ₹ to bill (P5 / Account), the "agreement pending" count | Tower → next stage → bookings → ₹ |
| PRJ-4 | **Tower comparison** | Which tower is ahead and which is behind? | Side-by-side bars: sold %, ₹ sold, average rate, collected %, due, construction % | Tower rows with the same measures |
| PRJ-5 | **Milestone timeline & delays** | Are stages on time, and what does delay cost in collections? | Planned vs actual timeline bars, delay days, ₹ waiting on delayed stages | Stage: planned, actual, delay, ₹ affected |

### 5 Inquiries (Topaz & champagne)
| Code | Report | Answers | Infographics | Table |
|---|---|---|---|---|
| ENQ-1 | **Inquiry funnel** | How many inquiries turn into bookings? | A funnel: New → Contacted → Visit scheduled → Visit done → Negotiation → Booked, plus Lost, with conversion % per step and this period vs last | Step counts by project |
| ENQ-2 | **Source performance** | Which sources bring real buyers? | Bars: inquiries, visits, bookings, ₹ booked per source; a conversion % donut | Source rows (Walk-in, Broker, Website, Referral, Campaign, Brochure) |
| ENQ-3 | **Follow-up discipline** | Are we following up on time? | Cubes: due today, overdue, missed, on-time %; bars per sales person | Lead, owner, due date, days overdue, last note |
| ENQ-4 | **Site visits & conversion** | Do visits turn into bookings? | Visits per week bars, visit → booking %, by project and sales person | Visit register: date, lead, project, sales person, outcome |
| ENQ-5 | **Team pipeline & lost reasons** | What is each person's pipeline, and why do we lose? | Stacked bars of stage counts per person, lost-reason bars, lead-ageing bands | Person rows: open leads, pipeline ₹ (budget), booked, lost |

## What happens to today's 50 reports and Universal
- **Universal** stays as its own top entry; the 5 books stay.
- **The 50 classic reports** stay reachable under "Classic reports" until the new sections cover them. Nothing is removed without the owner's OK.

## Build order (after approval)
1. **One sample report first**, for the owner's approval of the section look: FIN-1 Money position (screen + PDF + Excel).
2. Then one section at a time (5 reports each), each independently tested (ties to ledger, ≤ 300 ms, PDF and Excel perfect): Financials → Customers → Inventories → Projects → Inquiries.
3. Simple Deep Reports afterwards. Stocks and Budgets first need their entry modules, which will be planned separately.
