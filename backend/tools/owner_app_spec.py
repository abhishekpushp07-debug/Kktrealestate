"""OA0 (REQ-1071…1073): the hand-written part of each owner-app report entry. Name, address and meaning come from the
code's report registry (tools/owner_app_docs.py); this file says what each report is for, how to read it and its levels.
Every id in the registry must have an entry here (the drift test checks it)."""

L_ALL = ["company", "project", "tower", "flat", "customer"]
L_TOWER = ["company", "project", "tower"]
L_FLAT = ["company", "project", "tower", "flat"]
L_CUST = ["company", "project", "tower", "customer"]
L_PRJ = ["company", "project"]


def _e(purpose, read, levels):
    return {"purpose": purpose, "read": read, "levels": levels}


SPEC = {
    "FIN-1": _e("One look at where all the money stands: deal, billed, received (P5 / Account), due, advance and the bank loan.",
                "`totals` is the company line. `towers` and `projects` split it; `top_due` lists the 10 biggest dues; `months` is the "
                "12-month receipts trend. Due = billed − received, never below 0; advance is shown apart. `totals.deal` is shown as "
                "**Total deal (incl. charges)**: agreement value plus every other charge on the booking, penalties such as "
                "cheque-bounce charges included, so it can be above UNI-BOOK's \"Total deal value\"; its `definitions[]` "
                "entry carries that note (show it as the tile's info text).", L_ALL),
    "FIN-2": _e("What came in over a period, by day, mode, bank and receiver, and what is still in hand or bounced.",
                "`totals.collected` for the period against `totals.prev` (the same length before it). `days` / `series` is the daily "
                "line; `modes`, `banks` split it; `in_hand` are cheques not yet cleared; `bounced` are returned ones.", L_ALL),
    "FIN-3": _e("Who owes what and for how long, so the owner knows whom to chase first.",
                "`totals.due` is the balance due; `bands` age it (not due, 0–30, 31–60, 61–90, 90+ days); `top` is the 10 biggest "
                "debtors; `debtors` / `customers` are the full lists; `trend` is the last 6 months.", L_ALL),
    "FIN-4": _e("GST billed by rate and month, and any gap in invoice numbers.",
                "`totals` gives taxable value, CGST, SGST, IGST and the total; `rates` and `months` split it; `gaps` lists missing "
                "invoice numbers (should be empty or explained).", L_FLAT),
    "FIN-5": _e("What money should come in over the next 12 months from plans and construction stages.",
                "`totals.now`, `next3`, `next12` are the expected inflows; `months` is the month line; `stages` the stage-wise bills "
                "still to raise; `unscheduled` has no date yet.", L_TOWER),
    "CUS-1": _e("Customer status: everything about one customer or all of them — deal, billed, received, due and advance, one card each.",
                "`totals` is the company line; `customers` has one row per customer with their bookings; `blocks` splits by tower.", L_CUST),
    "CUS-2": _e("Who pays on time and who does not, scored A to E.",
                "`bands` counts customers per score; `best` and `worst` are the top 10 each; `totals.on_time_pct` and `avg_days_late` "
                "sum up the company.", L_CUST),
    "CUS-3": _e("Today's call list: whom to call now, this week, or watch, with promises made.",
                "`cards` are the customers to call with amount and reason; `bands` group them (call now / this week / watch / later); "
                "`promises` lists payment promises and the missed ones.", L_CUST),
    "CUS-4": _e("Whose KYC and documents are complete, and what is missing.",
                "`totals.complete_pct`; `by_item` counts what is missing (PAN, Aadhaar, photo, agreement…); `rows` lists each booking "
                "with its missing items.", L_CUST),
    "CUS-5": _e("What was cancelled, transferred, refunded or waived, and what is still owed back.",
                "`cancellations`, `transfers`, `refunds`, `waivers` are the lists; `totals.refund_payable` is still to pay back; "
                "`forfeited` is kept as deduction.", L_CUST),
    "INV-1": _e("Flat status board: what is sold, booked, on hold, blocked and free, flat by flat.",
                "`totals` counts each status; `donut` is the same split; `towers` per tower; `board` is the floor-by-floor grid; "
                "`rows` one line per flat.", L_FLAT),
    "INV-2": _e("Unsold stock and its value at today's price list.",
                "`totals.units`, `area`, `value`, `avg_rate`; `bars` split by project, tower, type, floor and facing; `bands` by days "
                "unsold; `rows` one per unsold flat.", L_FLAT),
    "INV-3": _e("Which flat types sell, and at what real (realised) rate against the list rate.",
                "`types` per flat type with sold count, realised rate and discount; `rows` per sold flat.", L_FLAT),
    "INV-4": _e("Flats out of sale: holds (and when they expire), blocks and landowner units.",
                "`holds` with expiry (`totals.expiring_7d`); `blocked`, `landowner`; `reasons` and `timeline` explain them.", L_FLAT),
    "INV-5": _e("Parking and add-ons: allotted, free, blocked and their value.",
                "`by_type` and `by_tower` split the slots; `rows` one per slot; `addons` the extras sold.", L_FLAT),
    "PRJ-1": _e("Project snapshot: how each project is doing in one look — sold %, collected %, construction % and next stage.",
                "`totals` for the company or the picked project; `facts` the key lines; `towers` per tower; `trend` the last 6 months; "
                "`donut` sold vs unsold.", L_TOWER),
    "PRJ-2": _e("Construction vs billing: every completed stage should be billed.",
                "`stages` per tower and stage; `unbilled` lists completed stages not billed yet (should be empty); `reconciling` "
                "explains any timing difference.", L_TOWER),
    "PRJ-3": _e("When the next stage completes, how much gets billed (Account and P5).",
                "`table` per tower with the next amount; `timeline` the stage dates; `months` the expected billing months.", L_TOWER),
    "PRJ-4": _e("Which tower or project is ahead and which is behind on the same measures.",
                "`measures` lists what is compared; `towers` and `projects` side by side; `ranking` orders them.", L_TOWER),
    "PRJ-5": _e("Are stages on time, and what delay costs in collections.",
                "`totals` on time / delayed / running late; `rows` per stage with planned and actual dates; `delayed` and `replanned` "
                "lists.", L_TOWER),
    "ENQ-1": _e("How many inquiries turn into visits and bookings.",
                "`steps` is the funnel (inquiry → contacted → visit → booked / lost) with %; `projects` per project; `compare` vs the "
                "previous period.", L_PRJ),
    "ENQ-2": _e("Which lead sources bring real buyers.",
                "`sources` per source: leads, visits, bookings and booked value; `totals.best` is the strongest source.", L_PRJ),
    "ENQ-3": _e("Do we reply fast and follow up on time?",
                "`totals.median_h` first-reply time; `bands` reply-time bands; `due` follow-ups due / overdue; `people` per staff "
                "member.", L_PRJ),
    "ENQ-4": _e("Do site visits turn into bookings?",
                "`weekly` visits per week; `groups` by outcome; `visits` one per visit with its result.", L_PRJ),
    "ENQ-5": _e("Each person's pipeline, lead age and why leads are lost.",
                "`team` per person; `bands` by lead age; `reasons` why lost; `register` all open leads.", L_PRJ),
    "SAL-1": _e("Sales and bookings: what was booked, at what value, and whether agreements are signed.",
                "`totals.bookings`, `booked`, `signed_pct`, `this_month`; `monthly` per month; `register` one line per booking; "
                "`pending` agreements not signed.", L_ALL),
    "SAL-2": _e("How fast we sell and how long the stock will last.",
                "`totals.per_month` sales speed and `months_left` of stock; `trend` 12 months; `velocity` per tower.", L_FLAT),
    "SAL-3": _e("How much discount is given and how prices moved.",
                "`discounts` per booking (list vs agreed); `groups` by size of discount; `price_changes` and `price_lines` the "
                "price-list history.", L_ALL),
    "SAL-4": _e("Who sells, converts and collects best.",
                "`people` per sales person: bookings, value, cancellations, money received, leads and conversion %.",
                ["company", "project", "customer"]),
    "SAL-5": _e("Which bookings are healthy, on watch or at risk, and why.",
                "`bands` count healthy / watch / at risk; `rows` per booking with the reasons (dues, agreement pending, KYC "
                "incomplete).", L_ALL),
    "UNI-BOOK": _e("The universal book: one book for the whole company, a project, a tower or a customer — money, loan, inventory, "
                   "collections, dues, advances and customer pages.",
                   "`sections` holds each chapter (exec, money, loan, inventory, collections, dues, advances, towers, customers, "
                   "definitions); `ties` are its own tie-out checks; `scope` says what was included.", L_ALL),
    "CASH-DAY": _e("The P5 day book (Roznamcha): P5 in, P5 out and what is left in hand, day by day.",
                   "Opening + received − deposited − withdrawn − refunds = closing (`opening_cash_paise` … `closing_cash_paise`); "
                   "`by_mode`, `by_category`, `by_project` split the day; `pending` are cheques not cleared.", L_PRJ),
    "HISTORY": _e("Employee activity / global history: who did what, when, on which record.",
                  "`items` are history rows newest first (person, action, record, before → after); `next_cursor` gives the next page. "
                  "Options (people, modules, kinds, projects, towers) come from `/history/options`.",
                  ["company", "project", "tower", "customer"]),
}  # fmt: skip
