"""A1-d: Royal PDF and Excel for the five Financial reports, built from the same JSON the screen shows."""

import io
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Flowable, Paragraph, SimpleDocTemplate, Spacer

from reports_universal import royal as R
from reports_universal.book import SANS, SANS_B, SERIF_B, SYM, _tbl
from services.elite.style import register_fonts
from services.pdf import inr

COUNT = {"receipts", "invoices", "gaps", "debtors", "n", "in_hand_n", "bounced_n", "d90_n", "refunds_n"}
CUBES = {
    "FIN-1": [("deal", "Total deal (incl. charges)"), ("billed", "Bills raised"), ("received", "Received"), ("due", "Balance due"),
              ("notbilled", "Not yet billed"), ("advance", "Advance"), ("refunds_owed", "Refunds owed"),
              ("account", "Account"), ("p5", "P5"), ("loan", "Home-loan money")],
    "FIN-2": [("collected", "Collected"), ("prev", "Last period"), ("receipts", "Receipts"), ("avg", "Average receipt"),
              ("in_hand", "Cheques in hand"), ("bounced", "Bounced"), ("loan", "Home-loan money"), ("cash", "P5")],
    "FIN-3": [("due", "Total due"), ("overdue", "Overdue"), ("d90", "Over 90 days"), ("not_due", "Not yet due"),
              ("debtors", "Debtors")],
    "FIN-4": [("gst", "GST billed"), ("taxable", "Taxable value"), ("cgst", "CGST"), ("sgst", "SGST"),
              ("total", "Invoice total"), ("invoices", "Invoices"), ("gaps", "Series gaps")],
    "FIN-5": [("billed", "Billed, unpaid"), ("expected", "Expected"), ("now", "Past due"), ("next3", "Next 3 months"),
              ("next12", "Next 12 months"), ("unscheduled", "Not yet scheduled")],
    "CUS-1": [("customers", "Customers"), ("bookings", "Bookings"), ("due", "Total due"), ("advance", "Advance held"),
              ("net", "Net position"), ("advance_holders", "Advance holders"), ("family", "Family customers")],
}  # fmt: skip
COUNT |= {"customers", "bookings", "advance_holders", "family", "active", "score_A", "score_B", "score_C", "score_D",
          "score_E", "on_time_pct", "avg_days_late", "bounced", "call_now", "this_week", "watch", "later", "promises",
          "complete_pct", "complete", "missing_kyc", "missing_docs", "avg_days_pending", "cancellations", "transfers",
          "waivers_n"}  # fmt: skip
CUBES |= {
    "CUS-2": [("score_A", "Score A"), ("score_B", "Score B"), ("score_C", "Score C"), ("score_D", "Score D"),
              ("score_E", "Score E"), ("on_time_pct", "On-time %"), ("avg_days_late", "Average days late"),
              ("bounced", "Bounced cheques")],
    "CUS-3": [("call_now", "Call now"), ("call_now_amount", "Call-now overdue"), ("this_week", "This week"),
              ("this_week_amount", "Due this week"), ("watch", "Watch"), ("promises", "Promises noted")],
    "CUS-4": [("complete_pct", "Complete %"), ("complete", "Complete bookings"), ("missing_kyc", "Missing KYC"),
              ("missing_docs", "Missing documents"), ("avg_days_pending", "Average days pending")],
    "CUS-5": [("cancellations", "Cancellations"), ("refunds_owed", "Refunds owed"), ("refunds_paid", "Refunds paid"),
              ("forfeited", "Forfeited"), ("transfers", "Flat transfers"), ("waivers", "Waivers ₹")],
}  # fmt: skip
M, T, N = "m", "t", "n"
TABLES = {
    "FIN-1": [("Projects", "projects", [("project", "Project", T), ("n", "Bookings", N), ("deal", "Total deal (incl. charges)", M),
                                          ("billed", "Bills raised", M), ("received", "Received", M), ("due", "Balance due", M),
                                          ("notbilled", "Not yet billed", M)]),
              ("Towers", "towers", [("project", "Project", T), ("tower", "Tower", T), ("n", "Bookings", N),
                                     ("billed", "Bills raised", M), ("received", "Received", M), ("due", "Balance due", M)]),
              ("Top dues", "top_due", [("customer", "Customer", T), ("flat", "Flat", T), ("booking", "Booking", T),
                                       ("billed", "Bills raised", M), ("received", "Received", M), ("due", "Balance due", M)]),
              ("Months", "months", [("m", "Month", T), ("billed", "Billed", M), ("paid", "Paid", M)])],
    "FIN-2": [("Day book", "days", [("day", "Date", T), ("n", "Receipts", N), ("amount", "Collected", M)]),
              ("Modes", "modes", [("mode", "Method", T), ("n", "Receipts", N), ("amount", "Collected", M)]),
              ("Banks", "banks", [("bank", "Bank", T), ("mode", "Method", T), ("n", "Receipts", N),
                                  ("amount", "Collected", M), ("in_hand", "In hand", M)]),
              ("Receipts", "receipts", [("receipt", "Receipt no.", T), ("day", "Date", T), ("customer", "Customer", T),
                                        ("flat", "Flat", T), ("mode", "Method", T), ("bank", "Bank", T),
                                        ("status", "Status", T), ("amount", "Amount", M)])],
    "FIN-3": [("Ageing", "bands", [("band", "Band", T), ("n", "Bookings", N), ("amount", "Amount", M)]),
              ("Debtors", "debtors", [("customer", "Customer", T), ("flat", "Flat", T), ("booking", "Booking", T),
                                      ("due", "Due", M), ("overdue", "Overdue", M), ("d90", "90+ days", M),
                                      ("oldest_bill", "Bill no.", T)]),
              ("Customers", "customers", [("customer", "Customer", T), ("bookings", "Bookings", N), ("due", "Due", M),
                                          ("overdue", "Overdue", M), ("d90", "90+ days", M)]),
              ("Trend", "trend", [("day", "Date", T), ("due", "Due", M), ("overdue", "Overdue", M)])],
    "FIN-4": [("Invoices", "invoices", [("number", "Invoice", T), ("day", "Date", T), ("customer", "Customer", T),
                                        ("flat", "Flat", T), ("rate", "Rate %", N), ("taxable", "Taxable", M),
                                        ("cgst", "CGST", M), ("sgst", "SGST", M), ("gst", "GST", M), ("total", "Total", M)]),
              ("Rates", "rates", [("rate", "Rate %", N), ("n", "Invoices", N), ("taxable", "Taxable", M),
                                  ("gst", "GST", M), ("total", "Total", M)]),
              ("Series check", "gaps", [("number", "Bill no.", T), ("kind", "Type", T), ("reason", "Source", T)])],
    "FIN-5": [("By month", "months", [("bucket", "Date", T), ("billed", "Billed, unpaid", M),
                                      ("expected", "Expected", M), ("total", "Total", M)]),
              ("By project", "projects", [("project", "Project", T), ("billed", "Billed, unpaid", M),
                                          ("expected", "Expected", M), ("unscheduled", "No planned date", M)]),
              ("Stages", "stages", [("stage", "Stage", T), ("n", "Bookings", N), ("date", "Date", T),
                                    ("expected", "Expected", M)])],
}  # fmt: skip
TABLES["CUS-1"] = [
    ("Customers", "customers", [("customer", "Customer", T), ("code", "Code", T), ("customer_type", "Type", T),
                                ("kyc", "KYC", T), ("billed", "Billed", M), ("received", "Received", M),
                                ("waived", "Waived", M), ("due", "Balance due", M), ("advance", "Advance", M),
                                ("net", "Net position", M)]),
    ("Blocks", "blocks", [("type", "Type", T), ("customers", "Customers", N), ("billed", "Billed", M),
                          ("received", "Received", M), ("due", "Balance due", M), ("advance", "Advance", M)]),
    ("Bookings", "book_rows", [("customer", "Customer", T), ("booking", "Booking", T), ("flat", "Flat", T),
                               ("tower", "Tower", T), ("agreement", "Agreement", T), ("billed", "Billed", M),
                               ("received", "Received", M), ("due", "Balance due", M), ("advance", "Advance", M)]),
]  # fmt: skip
TABLES |= {
    "CUS-2": [
        ("Customers", "customers", [("customer", "Customer", T), ("customer_type", "Type", T), ("score", "Score", T),
                                    ("on_time_pct", "On time %", N), ("avg_days_late", "Avg days late", N),
                                    ("bills_due", "Bills due", N), ("late", "Paid late", N), ("bounces", "Bounces", N),
                                    ("waivers", "Waivers", N), ("reminders", "Reminders", N),
                                    ("last_payment", "Last payment", T)]),
        ("Trend", "trend", [("m", "Month", T), ("bills", "Bills due", N), ("on_time_pct", "On time %", N)]),
    ],
    "CUS-3": [
        ("Call list", "cards", [("band", "Band", T), ("customer", "Customer", T), ("flat", "Flat", T),
                                ("phone", "Phone", T), ("overdue", "Overdue", M), ("due", "Due", M),
                                ("oldest_age", "Oldest bill (days)", N), ("about", "About", T),
                                ("promise_note", "Promise note", T), ("last_contact", "Last contact", T),
                                ("sales", "Sales person", T)]),
    ],
    "CUS-4": [
        ("Bookings", "rows", [("customer", "Customer", T), ("flat", "Flat", T), ("booking", "Booking", T),
                              ("complete_pct", "Complete %", N), ("missing_text", "Missing", T),
                              ("days_pending", "Days pending", N)]),
        ("Items", "by_item", [("item", "Item", T), ("missing", "Missing", N), ("required", "Required", N)]),
        ("Projects", "projects", [("project", "Project", T), ("bookings", "Bookings", N), ("complete", "Complete", N),
                                  ("complete_pct", "Complete %", N)]),
    ],
    "CUS-5": [
        ("Cancellations", "cancellations", [("booking", "Booking", T), ("customer", "Customer", T), ("date", "Date", T),
                                            ("reason", "Reason", T), ("deal", "Deal", M), ("received", "Received", M),
                                            ("forfeited", "Forfeited", M), ("refund_owed", "Refund owed", M),
                                            ("refund_paid", "Refund paid", M), ("by", "Cancelled by", T)]),
        ("Refunds", "refunds", [("number", "Refund no.", T), ("booking", "Booking", T), ("kind", "Type", T),
                                ("status", "Status", T), ("amount", "Amount", M), ("due_by", "Due by", T),
                                ("paid_date", "Paid on", T), ("approved_by", "Approved by", T)]),
        ("Transfers", "transfers", [("label", "What", T), ("booking", "Booking", T), ("customer", "Customer", T),
                                    ("date", "Date", T), ("move", "From → to flat", T), ("by", "By", T)]),
        ("Waivers", "waivers", [("number", "Waiver no.", T), ("cn", "Credit note", T), ("booking", "Booking", T),
                                ("amount", "Amount", M), ("reason", "Reason", T), ("status", "Status", T),
                                ("requested_by", "Requested by", T), ("approved_by", "Approved by", T)]),
    ],
}  # fmt: skip


COUNT |= {"total", "available", "hold", "booked", "sold", "blocked", "not_for_sale", "landowner", "units", "area",
          "avg_days", "types", "area_sold", "on_hold", "expiring_7d", "slots", "allotted", "free"}  # fmt: skip
CUBES |= {
    "INV-1": [("total", "Total"), ("available", "Available"), ("hold", "Hold"), ("booked", "Booked"), ("sold", "Sold"),
              ("blocked", "Blocked"), ("not_for_sale", "Not for sale"), ("landowner", "Landowner")],
    "INV-2": [("units", "Unsold units"), ("area", "Sq ft"), ("value", "Value at list price"),
              ("avg_rate", "Average ₹/sq ft"), ("avg_days", "Average days unsold")],
    "INV-3": [("types", "Types"), ("sold", "Sold"), ("area_sold", "Area sold"),
              ("avg_realised_rate", "Average realised ₹/sq ft"), ("avg_discount", "Average discount")],
    "INV-4": [("on_hold", "On hold"), ("expiring_7d", "Expiring in 7 days"), ("blocked", "Blocked"),
              ("not_for_sale", "Not for sale"), ("landowner", "Landowner")],
    "INV-5": [("slots", "Slots"), ("allotted", "Allotted"), ("free", "Free"), ("blocked", "Blocked"), ("value", "Value")],
}  # fmt: skip
TABLES |= {
    "INV-1": [("Towers", "towers", [("project", "Project", T), ("tower", "Tower", T), ("total", "Total", N),
                                    ("Available", "Available", N), ("Hold", "Hold", N), ("Booked", "Booked", N),
                                    ("Sold", "Sold", N), ("Blocked", "Blocked", N), ("Not for sale", "Not for sale", N)]),
              ("Flats", "rows", [("flat_code", "Flat", T), ("flat_type", "Type", T), ("area", "Area sq ft", N),
                                 ("status", "Status", T), ("category", "Owner share", T)])],
    "INV-2": [("Price list", "rows", [("flat_code", "Flat", T), ("flat_type", "Type", T), ("area", "Area sq ft", N),
                                      ("status", "Status", T), ("flat_value", "Flat value", M), ("parking", "Parking", M),
                                      ("maintenance", "Maintenance", M), ("other_costs", "Other costs", M),
                                      ("price", "List price", M), ("days_unsold", "Days unsold", N)]),
              ("Days unsold", "bands", [("band", "Band", T), ("n", "Flats", N)])],
    "INV-3": [("Types", "types", [("type", "Type", T), ("units", "Units", N), ("sold", "Sold", N),
                                  ("sold_pct", "Sold %", N), ("area_sold", "Area sold", N), ("list_rate", "List ₹/sq ft", M),
                                  ("realised_rate", "Realised ₹/sq ft", M), ("discount", "Discount", M)])],
    "INV-4": [("Holds", "holds", [("flat_code", "Flat", T), ("held_by", "Held by", T), ("customer_name", "For", T),
                                  ("since", "Since", T), ("expires_on", "Expires", T), ("reason", "Reason", T)]),
              ("Blocked & Not for sale", "blocked", [("flat_code", "Flat", T), ("status", "Status", T)]),
              ("Landowner", "landowner", [("flat_code", "Flat", T), ("status", "Status", T)])],
    "INV-5": [("Slots", "rows", [("number", "Slot", T), ("type", "Type", T), ("tower", "Tower", T),
                                 ("status", "Status", T), ("allotted_to", "Allotted to", T), ("price", "Value", M)]),
              ("Add-ons", "addons", [("charge", "Charge", T), ("n", "Bookings", N), ("amount", "Amount", M)])],
}  # fmt: skip


COUNT |= {"units", "sold", "stages_done", "stages", "unbilled_n", "towers_pending", "agreement_pending", "towers",
          "projects", "on_time", "delayed", "running_late", "avg_delay", "not_scheduled", "replanned", "bookings",
          "done", "n_stages", "delay_days", "replans", "bookings_billed", "score"}  # fmt: skip
PCT = {"sold_pct", "collected_pct", "construction_pct", "billed_pct", "next_stage"}  # next_stage: text, not ₹
COUNT |= PCT
CUBES |= {
    "PRJ-1": [("sold_pct", "Sold %"), ("value_sold", "₹ sold"), ("collected_pct", "Collected %"), ("due", "Due"),
              ("construction_pct", "Construction %"), ("next_stage", "Next stage"), ("agreement_pending", "Agreement pending")],
    "PRJ-2": [("stages_done", "Stages done"), ("billed", "Billed ₹"), ("unbilled_n", "Unbilled completed"),
              ("unbilled", "₹ unbilled")],
    "PRJ-3": [("towers_pending", "Towers with a next stage"), ("next_amount", "₹ to bill on the next stage"),
              ("next_account", "Account share"), ("next_p5", "P5 share"), ("agreement_pending", "Agreement pending")],
    "PRJ-4": [("towers", "Towers"), ("projects", "Projects"), ("value_sold", "₹ sold"), ("due", "Due")],
    "PRJ-5": [("on_time", "On time"), ("delayed", "Delayed"), ("running_late", "Running late"),
              ("avg_delay", "Average delay days"), ("waiting", "₹ waiting on delay")],
}  # fmt: skip
# A5 ENQ-1…5 Inquiries
ENQ_MONEY = {"booked_value", "pipeline_value"}  # A5: every other ENQ cube is a count, kept out of the shared COUNT
CUBES |= {
    "ENQ-1": [("inquiries", "Inquiries"), ("contacted_pct", "Contacted %"), ("visit_pct", "Visit %"),
              ("booked_pct", "Booked %"), ("lost_pct", "Lost %")],
    "ENQ-2": [("best", "Best source"), ("bookings", "Bookings"), ("booked_value", "₹ booked"), ("leads", "Leads")],
    "ENQ-3": [("median_h", "Median first reply (h)"), ("due_today", "Due today"), ("overdue", "Overdue"),
              ("missed", "Missed"), ("on_time_pct", "On-time %")],
    "ENQ-4": [("visits", "Visits"), ("completed", "Completed"), ("no_show", "No-show"),
              ("conversion_pct", "Visit → booking %"), ("repeat", "Repeat visits")],
    "ENQ-5": [("open", "Open leads"), ("pipeline_value", "Pipeline value (stated budgets)"), ("booked", "Booked"),
              ("lost", "Lost"), ("avg_age", "Average age (days)")],
}  # fmt: skip
_LD = [("lead_number", "Lead no.", T), ("name", "Lead", T), ("phone", "Phone", T), ("project", "Project", T),
       ("source", "Source", T), ("owner", "Sales person", T), ("status", "Stage", T)]  # fmt: skip
TABLES |= {
    "ENQ-1": [("Funnel", "steps", [("label", "Step", T), ("reached", "Reached", N), ("pct", "% of inquiries", N),
                                   ("step_pct", "From previous step", N), ("now", "Now in stage", N)]),
              ("By project", "projects", [("project", "Project", T), ("inquiries", "Inquiries", N), ("Contacted", "Contacted", N),
                                          ("Visit done", "Visit done", N), ("Booked", "Booked", N), ("lost", "Lost", N)]),
              ("Period compare", "compare", [("period", "Period", T), ("from", "From", T), ("to", "To", T),
                                             ("inquiries", "Inquiries", N), ("booked", "Booked", N), ("lost", "Lost", N)])],
    "ENQ-2": [("Sources", "sources", [("source", "Source", T), ("leads", "Inquiries", N), ("visited", "Visited", N),
                                      ("converted", "Bookings", N), ("lost", "Lost", N), ("conversion_pct", "Conversion %", N),
                                      ("booking_value", "₹ booked", M)])],
    "ENQ-3": [("Response bands", "bands", [("band", "First reply", T), ("n", "Leads", N)]),
              ("Due and overdue", "due", [*_LD[:3], ("owner", "Sales person", T), ("next_follow_up", "Due", T),
                                          ("follow_up_days_late", "Days overdue", N), ("last_note", "Last note", T)]),
              ("On time vs late per person", "people", [("owner", "Sales person", T), ("on_time", "On time", N),
                                                        ("late", "Late", N), ("on_time_pct", "On-time %", N)]),
              ("Logged follow-ups", "discipline", [("lead_number", "Lead no.", T), ("owner", "Sales person", T),
                                                   ("promised", "Promised", T), ("logged", "Logged", T), ("result", "Result", T)])],
    "ENQ-4": [("Weekly", "weekly", [("week", "Week of", T), ("visits", "Visits", N), ("completed", "Completed", N),
                                    ("converted", "Booked", N), ("conversion_pct", "Visit → booking %", N)]),
              ("By project & person", "groups", [("project", "Project", T), ("owner", "Sales person", T), ("visits", "Visits", N),
                                                 ("completed", "Completed", N), ("no_show", "No-show", N),
                                                 ("conversion_pct", "Visit → booking %", N)]),
              ("Visit register", "visits", [("visit_number", "Visit", T), ("date", "Date", T), ("name", "Visitor", T),
                                            ("project", "Project", T), ("status", "Status", T), ("outcome", "Outcome", T),
                                            ("owner", "Sales person", T), ("converted", "Booked", T)])],
    "ENQ-5": [("Pipeline per person", "team", [("owner", "Sales person", T), ("open", "Open", N), ("new", "New", N),
                                               ("contacted", "Contacted", N), ("visit_scheduled", "Visit booked", N),
                                               ("visit_done", "Visited", N), ("negotiation", "Negotiating", N),
                                               ("converted", "Booked", N), ("lost", "Lost", N)]),
              ("Ageing bands", "bands", [("band", "Age", T), ("n", "Open leads", N)]),
              ("Lost reasons", "reasons", [("reason", "Reason", T), ("n", "Leads", N)]),
              ("Lead register", "register", [*_LD, ("created_on", "Enquiry", T), ("age_days", "Age (days)", N),
                                             ("next_follow_up", "Next follow-up", T)])],
}  # fmt: skip
# A6 SAL-1…5 Sales & Bookings (cube kinds scoped like ENQ: only the money keys are ₹)
SAL_MONEY = {"booked", "avg_ticket", "value_month", "value", "discount", "received", "list", "agreed", "list_value",
             "this_month_value", "avg_rate"}  # fmt: skip
CUBES |= {
    "SAL-1": [("bookings", "Bookings"), ("booked", "₹ booked"), ("avg_ticket", "Average ticket"),
              ("signed_pct", "Agreement signed %"), ("cancelled", "Cancelled")],
    "SAL-2": [("units_month", "Units this month"), ("value_month", "₹ this month"), ("per_month", "Units per month"),
              ("months_left", "Months of stock left"), ("avg_rate", "Average rate")],
    "SAL-3": [("discount", "Discount ₹"), ("avg_pct", "Average discount %"), ("with_discount", "Bookings with discount"),
              ("rate_changes", "Rate-card changes")],
    "SAL-4": [("top", "Top seller"), ("bookings", "Bookings"), ("booked", "₹ booked"), ("conv_pct", "Leads → booked %"),
              ("received", "Received ₹")],
    "SAL-5": [("healthy", "Healthy"), ("watch", "Watch"), ("at_risk", "At risk"), ("agreement_pending", "Agreement pending"),
              ("kyc_incomplete", "KYC incomplete")],
}  # fmt: skip
_BK = [("booking_number", "Booking", T), ("customer_name", "Customer", T)]
TABLES |= {
    "SAL-1": [("Monthly", "monthly", [("month", "Month", T), ("units", "Bookings", N), ("value", "₹ booked", M)]),
              ("Register", "register", [*_BK, ("booking_date", "Booked", T), ("project", "Project", T), ("flat", "Flat", T),
                                        ("flat_type", "Type", T), ("value", "₹ booked", M), ("list_value", "List value", M),
                                        ("discount", "Discount", M), ("agreement_state", "Agreement", T),
                                        ("booking_status", "Status", T), ("sales_person", "Sales person", T)]),
              ("Agreements pending", "pending", [*_BK, ("booking_date", "Booked", T), ("days_pending", "Days pending", N)])],
    "SAL-2": [("12-month trend", "trend", [("month", "Month", T), ("units", "Units", N), ("value", "₹", M)]),
              ("By project & type", "by_project_type", [("project", "Project", T), ("flat_type", "Type", T),
                                                        ("bookings", "Units", N), ("value", "₹", M), ("area", "Area sq ft", N),
                                                        ("avg_rate", "Average rate", M)]),
              ("Velocity", "velocity", [("project", "Project", T), ("tower", "Tower", T), ("flats", "Flats", N),
                                        ("unsold", "Unsold", N), ("m3", "Last 3 m", N), ("m6", "Last 6 m", N),
                                        ("m12", "Last 12 m", N), ("per_month", "Per month", N), ("months_left", "Months left", N)])],
    "SAL-3": [("Discounts", "discounts", [*_BK, ("booking_date", "Booked", T), ("sales_person", "Sales person", T),
                                          ("list", "List", M), ("agreed", "Agreed", M), ("discount", "Discount", M),
                                          ("pct", "Discount %", N), ("reason", "Reason", T), ("recorded_by", "Recorded by", T),
                                          ("later_changes", "Later changes", T)]),
              ("By reason & person", "groups", [("by", "By", T), ("group", "Group", T), ("bookings", "Bookings", N),
                                                ("discount", "Discount", M), ("pct", "Discount %", N)]),
              ("Price changes", "price_lines", [("project", "Project", T), ("name", "Rate card", T), ("activated_on", "Activated", T),
                                                ("flat_type", "Type", T), ("rate", "Rate / sq ft", N), ("change", "Change ₹", N),
                                                ("change_pct", "Change %", N), ("applied_on", "Applied", T),
                                                ("applied_count", "Flats applied", N)])],
    "SAL-4": [("People", "people", [("sales_person", "Sales person", T), ("bookings", "Bookings", N), ("booked", "₹ booked", M),
                                    ("avg_discount_pct", "Avg discount %", N), ("cancelled", "Cancelled", N),
                                    ("leads", "Leads", N), ("conv_pct", "Leads → booked %", N), ("received", "Received ₹", M)])],
    "SAL-5": [("Bands by tower", "bands", [("project", "Project", T), ("tower", "Tower", T), ("Healthy", "Healthy", N),
                                           ("Watch", "Watch", N), ("At risk", "At risk", N)]),
              ("Bookings", "rows", [*_BK, ("project", "Project", T), ("flat", "Flat", T), ("health", "Health", T),
                                    ("why", "Why", T), ("days_overdue", "Days overdue", N), ("kyc", "KYC", T)])],
}  # fmt: skip
_PT = [("project", "Project", T), ("tower", "Tower", T)]
TABLES |= {
    "PRJ-1": [("Towers", "towers", [*_PT, ("sold_pct", "Sold %", N), ("value_sold", "₹ sold", M),
                                    ("collected_pct", "Collected %", N), ("due", "Due", M),
                                    ("construction_pct", "Construction %", N), ("next_stage", "Next stage", T)])],
    "PRJ-2": [("Towers", "towers", [*_PT, ("done", "Stages done", N), ("n_stages", "Stages", N),
                                    ("construction_pct", "Construction %", N), ("billed_pct", "Billed %", N),
                                    ("billed", "Billed", M), ("unbilled_n", "Unbilled", N), ("unbilled", "₹ unbilled", M)]),
              ("Unbilled", "unbilled", [("booking", "Booking", T), ("tower", "Tower", T), ("stage", "Stage", T),
                                        ("instalment", "Instalment", T), ("amount", "Expected", M)]),
              ("Stages", "stages", [("tower", "Tower", T), ("stage", "Stage", T), ("completed_on", "Completed", T),
                                    ("bookings_billed", "Bookings billed", N), ("billed", "Billed", M),
                                    ("unbilled", "Unbilled", M)]),
              ("Reconciling item",
               "reconciling_rows", [("tower", "Tower", T), ("amount", "Amount", M)])],
    "PRJ-3": [("Next stage", "table", [*_PT, ("next_stage", "Next stage", T), ("planned", "Planned", T),
                                       ("bookings", "Bookings", N), ("amount", "₹ to bill", M), ("account", "Account", M),
                                       ("p5", "P5", M), ("agreement_pending", "Agreement pending", N)]),
              ("Months", "months", [("month", "Month", T), ("amount", "₹ to bill", M)])],
    "PRJ-4": [("Towers", "towers", [*_PT, ("sold_pct", "Sold %", N), ("value_sold", "₹ sold", M),
                                    ("avg_rate", "Average rate", M), ("collected_pct", "Collected %", N),
                                    ("due", "Due", M), ("construction_pct", "Construction %", N), ("score", "Ahead on", N)]),
              ("Projects", "projects", [("project", "Project", T), ("sold_pct", "Sold %", N), ("value_sold", "₹ sold", M),
                                        ("avg_rate", "Average rate", M), ("collected_pct", "Collected %", N),
                                        ("due", "Due", M), ("construction_pct", "Construction %", N)])],
    "PRJ-5": [("Stages", "rows", [*_PT, ("stage", "Stage", T), ("state", "State", T), ("baseline", "Baseline", T),
                                  ("planned", "Planned", T), ("actual", "Actual", T), ("delay_days", "Delay days", N),
                                  ("replanned", "Re-planned", T), ("waiting", "₹ waiting", M)])],
}  # fmt: skip


def _cols(code: str, cols: list, rows: list) -> list:
    """CUS: a column no row carries (an amount not sent to an Account-only viewer) is left out. FIN unchanged."""
    return [c for c in cols if not code.startswith(("CUS", "INV", "PRJ", "ENQ", "SAL")) or any(c[0] in r for r in rows)]


SAPPHIRE = colors.HexColor("#143b8c")
JEWELS = [R.MEASURE[k] for k in R.MEASURE]
PDF_ROWS = 400  # the PDF is a reading copy; Excel always carries every row


def _scope(out):
    per = f"{out['from_date']} to {out['to_date']}" if out.get("from_date") else f"As of {out.get('as_of') or 'today'}"
    return per + (" · Account figures" if out.get("account_only") else "")


def _cubes(code, out):
    t = out["totals"]
    cnt = ((lambda k: k not in ENQ_MONEY) if code.startswith("ENQ") else (lambda k: k not in SAL_MONEY)
           if code.startswith("SAL") else (lambda k: k in COUNT))  # fmt: skip
    return [(lbl, t[k], cnt(k)) for k, lbl in CUBES[code] if k in t]


def _fmt(v, kind):
    if kind == M:
        return inr(v or 0)
    return "—" if v in (None, "") else str(v)


class _CubeRow(Flowable):
    def __init__(self, cubes, w=523):
        super().__init__()
        self.cubes, self.w, self.per = cubes, w, 4
        self.rows = (len(cubes) + self.per - 1) // self.per
        self.height = self.rows * 62

    def wrap(self, *_):
        return self.w, self.height

    def draw(self):
        cw = (self.w - (self.per - 1) * 8) / self.per
        for i, (lbl, v, cnt) in enumerate(self.cubes):
            r, col = divmod(i, self.per)
            x, y = col * (cw + 8), self.height - (r + 1) * 62 + 4
            R.cube(
                self.canv, x, y, cw, 54, JEWELS[i % len(JEWELS)], lbl, str(v) if cnt else inr(v), fonts=(SANS, SANS_B)
            )


def _sym(s):
    for g in "▲▼→✓":
        s = s.replace(g, f'<font name="{SYM}">{g}</font>')
    return s.replace("&", "&amp;") if "<font" not in s else s


def pdf(code: str, out: dict, filters: str = "") -> bytes:
    """Two passes: the first counts the pages, so every footer can say "Page x of y" (iteration 48)."""
    register_fonts()
    pages = _pdf(code, out, filters, None)[1]
    return _pdf(code, out, filters, pages)[0]


def _pdf(code: str, out: dict, filters: str, total: int | None) -> tuple[bytes, int]:
    buf, seen = io.BytesIO(), [0]
    head = f"{code} · {out['name']}"

    def page(c, doc):
        w, h = A4
        c.saveState()
        R.page_wash(c, w, h)
        c.setFont(SERIF_B, 15)
        c.setFillColor(colors.HexColor("#0B1B3A"))
        c.drawString(36, h - 40, head)
        c.setFont(SANS, 8)
        c.drawString(36, h - 54, f"{out['question']}  ·  {_scope(out)}")
        c.drawString(36, h - 66, filters)
        seal = {"INV": "Ties to inventory ", "ENQ": "Ties to lead reports ", "SAL": "Ties to booking reports "}.get(
            code[:3], "Ties to ledger "
        )
        foot = f"KKT Powerful Reports · {code} · " + (seal if out.get("ties_ok") else "Tie-out failed ")
        c.drawString(36, 24, foot)
        c.setFont(SYM, 8)
        c.drawString(36 + c.stringWidth(foot, SANS, 8), 24, "✓" if out.get("ties_ok") else "✗")
        c.setFont(SANS, 8)
        seen[0] = doc.page
        c.drawRightString(w - 36, 24, f"Page {doc.page} of {total or '…'}")
        c.restoreState()

    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=82, bottomMargin=44,
                            title=head, author="KKT ERP")  # fmt: skip
    h2 = ParagraphStyle("h2", fontName=SANS_B, fontSize=10.5, spaceBefore=10, spaceAfter=5)
    body = ParagraphStyle("b", fontName=SANS, fontSize=8.2, leading=11)
    story = [Paragraph(_sym(filters), body), Spacer(1, 4)] if filters else []  # on the cover too, not only the header
    story += [_CubeRow(_cubes(code, out)), Spacer(1, 6), Paragraph("What this tells you", h2)]
    story += [Paragraph("• " + _sym(x), body) for x in out.get("insights") or []]
    for title, key, cols in TABLES[code]:
        rows = out.get(key) or []
        if not rows:
            continue
        cols = _cols(code, cols, rows)
        story.append(
            Paragraph(
                title + (f" (first {PDF_ROWS} of {len(rows)} — every row is in Excel)" if len(rows) > PDF_ROWS else ""),
                h2,
            )
        )
        money = {i for i, c in enumerate(cols) if c[2] == M}
        data = [[r.get(k) if kind == M else _fmt(r.get(k), kind) for k, _, kind in cols] for r in rows[:PDF_ROWS]]
        story.append(_tbl([c[1] for c in cols], data, money=money, size=7))
    story.append(Paragraph("Tie-out", h2))
    story.append(_tbl(["Check", "Result"], [[x["check"], "OK" if x["ok"] else "Off"] for x in out.get("ties") or []]))
    story.append(Paragraph("Definitions", h2))
    story += [Paragraph(f"<b>{d['term']}</b> — {d['text']}", body) for d in out.get("definitions") or []]
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return buf.getvalue(), seen[0]


RUPEE = "[>=10000000]₹##\\,##\\,##\\,##0.00;[>=100000]₹##\\,##\\,##0.00;₹##,##0.00"
HEAD = PatternFill("solid", fgColor="0E8796")


def _sheet(ws, head, rows, kinds):
    ws.append(head)
    for c in ws[ws.max_row]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), HEAD
    for r in rows:
        ws.append([(v or 0) / 100 if k == M else v for v, k in zip(r, kinds, strict=True)])
        for c, k in zip(ws[ws.max_row], kinds, strict=True):
            if k == M:
                c.number_format = RUPEE
    for i, h in enumerate(head):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = max(12, min(44, len(h) + 6))


def _flat(r: dict) -> dict:
    """A detail row as plain cells: internal _/k_ keys dropped, a dict spread to "key · sub", a list joined."""
    o: dict = {}
    for k, v in r.items():
        if k.startswith(("_", "k_")):
            continue
        if isinstance(v, dict):
            o |= {f"{k} · {s}": x for s, x in v.items()}
        elif isinstance(v, list):
            o[k] = ", ".join(str(x) for x in v)
        else:
            o[k] = v
    return o


DATA_MONEY = {c[0] for ts in TABLES.values() for _, _, cols in ts for c in cols if c[2] == M} | {
    "flat_received", "other_received", "p5", "account", "loan", "open", "igst", "agreement_value", "deal_value",
    "p5_mode", "account_received", "account_due", "other_due", "p5_received", "p5_due", "due_soon", "refund_payable",
}  # fmt: skip


def _data_sheet(wb, rows):
    """A1 REQ-766 / A2 REQ-812: one row per detail row, every column, no merges, autofilter, frozen header, ₹ format."""
    if rows is None:
        return
    flat = [_flat(r) for r in rows]
    cols = list(dict.fromkeys(k for r in flat for k in r))
    ws = wb.create_sheet("Data")
    _sheet(ws, cols, [[r.get(k) for k in cols] for r in flat], [M if k in DATA_MONEY else T for k in cols])
    ws.freeze_panes = "A2"
    if cols:
        ws.auto_filter.ref = ws.dimensions


def xlsx(code: str, out: dict, filters: str = "") -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append([f"{code} · {out['name']}"])
    ws["A1"].font = Font(bold=True, size=14)
    ws.append([out["question"]])
    ws.append([_scope(out)])
    ws.append([filters])
    _sheet(ws, ["Figure", "Value"], [[lbl, v] for lbl, v, _ in _cubes(code, out)], [T, T])
    for i, (_, v, cnt) in enumerate(_cubes(code, out)):
        c = ws.cell(6 + i, 2, v if cnt else v / 100)
        c.number_format = "0" if cnt else RUPEE
    ws.append([])
    ws.append(["What this tells you"])
    for x in out.get("insights") or []:
        ws.append([x])
    ws.append([])
    ws.append(["Tie-out", "Result"])
    for x in out.get("ties") or []:
        ws.append([x["check"], "OK" if x["ok"] else "Off"])
    ws.append([])
    ws.append(["Definitions"])
    for d in out.get("definitions") or []:
        ws.append([d["term"], d["text"]])
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 46, 60
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=False, vertical="top")
    for title, key, cols in TABLES[code]:
        cols = _cols(code, cols, out.get(key) or [])
        s = wb.create_sheet(title[:31])
        _sheet(
            s, [c[1] for c in cols], [[r.get(k) for k, _, _ in cols] for r in out.get(key) or []], [c[2] for c in cols]
        )
        s.freeze_panes = "A2"
    _data_sheet(wb, out.get("data_rows"))
    wb.properties.title, wb.properties.creator = f"{code} · {out['name']}", "KKT ERP"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _day(d: str) -> str:
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


CHIPS = [("projects", "Project"), ("towers", "Tower"), ("flat_types", "BHK"), ("floor_bands", "Floors"),
         ("facing", "Facing"), ("customer_type", "Customer type"), ("sales", "Sales person"), ("statuses", "Status"),
         ("modes", "Mode"), ("banks", "Bank"), ("clearing", "Clearing"), ("received_by", "Received by")]  # fmt: skip
P5_WORD = re.compile(r"p5|cash|counter", re.IGNORECASE)


def filter_line(f: dict, names: dict, p5: bool) -> str:
    """The filters the viewer applied, in plain words: "Filters: Project = Shree Ganesh Heights · Tower = A, B".
    "Filters: none (all data)" when none are set. An Account-only viewer never gets a P5 chip or value."""
    chips = []
    for k, label in CHIPS:
        vals = [names.get(v, v) for v in f.get(k) or []]
        if not p5:
            vals = [v for v in vals if not P5_WORD.search(str(v))]
        if k == "towers":
            vals = [str(v).removeprefix("Tower ").strip() for v in vals]
        if vals:
            chips.append(f"{label} = {', '.join(map(str, vals))}")
    if f.get("from_date") or f.get("to_date"):
        chips.append(
            f"Period = {_day(f.get('from_date') or f['to_date'])} – {_day(f.get('to_date') or f['from_date'])}"
        )
    if f.get("as_of"):
        chips.append(f"As of = {_day(f['as_of'])}")
    return "Filters: " + (" · ".join(chips) if chips else "none (all data)")


class _Mark(Flowable):
    """Zero-size marker: records the page a customer's statement starts on (for the contents)."""

    def __init__(self, key, pages):
        super().__init__()
        self.key, self.pages = key, pages

    def wrap(self, *_):
        return 0, 0

    def draw(self):
        self.pages[self.key] = self.canv.getPageNumber()


def book_pdf(out: dict, lines: dict, filters: str = "") -> bytes:
    """CUS-1 Statement Book: cover + contents, then one statement per customer on a new page (Regular, then
    Family); "Page x of y" and the filters on every page. Two passes: page count and contents page numbers."""
    register_fonts()
    pages: dict = {}
    _, total = _book(out, lines, filters, None, pages)
    return _book(out, lines, filters, total, dict(pages))[0]


def _book(out, lines, filters, total, pages):
    from reportlab.platypus import PageBreak

    buf, seen, ao = io.BytesIO(), [0], out.get("account_only")
    head = "CUS-1 · Customer 360 Statement Book"

    def page(c, doc):
        w, h = A4
        c.saveState()
        R.page_wash(c, w, h)
        c.setFillColor(SAPPHIRE)
        c.rect(0, h - 10, w, 10, stroke=0, fill=1)
        c.setFont(SERIF_B, 14)
        c.drawString(36, h - 40, head)
        c.setFont(SANS, 8)
        c.drawString(36, h - 54, f"Customers  ·  {_scope(out)}")
        c.drawString(36, h - 66, filters)
        c.drawString(
            36,
            24,
            "KKT Powerful Reports · Customers · "
            + (
                {"INV": "Ties to inventory ✓", "ENQ": "Ties to lead reports ✓", "SAL": "Ties to booking reports ✓"}.get(
                    str(out.get("code", ""))[:3], "Ties to ledger ✓"
                )
                if out.get("ties_ok")
                else "Tie-out failed"
            ),
        )
        seen[0] = doc.page
        c.drawRightString(w - 36, 24, f"Page {doc.page} of {total or '…'}")
        c.restoreState()

    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=82, bottomMargin=44,
                            title=head, author="KKT ERP")  # fmt: skip
    h1 = ParagraphStyle("h1", fontName=SERIF_B, fontSize=22, leading=26, textColor=SAPPHIRE, spaceAfter=6)
    h2 = ParagraphStyle("h2", fontName=SANS_B, fontSize=10.5, spaceBefore=10, spaceAfter=5)
    body = ParagraphStyle("b", fontName=SANS, fontSize=8.2, leading=11)
    story = [Paragraph("Customer 360 Statement Book", h1), Paragraph(_sym(filters), body), Spacer(1, 6),
             _CubeRow(_cubes("CUS-1", out)), Spacer(1, 6), Paragraph("Contents", h2)]  # fmt: skip
    con = []
    for c in out["customers"]:
        con.append(
            [
                c["customer"],
                c["customer_type"],
                c.get("code") or "",
                inr(c["due"]),
                str(pages.get(c["customer_id"], "…")),
            ]
        )
    story.append(_tbl(["Customer", "Type", "Code", "Balance due", "Page"], con, money={3}, size=7))
    for c in out["customers"]:
        story += [PageBreak(), _Mark(c["customer_id"], pages)]
        story.append(
            Paragraph(f"{_sym(c['customer'])} <font size=9>· {c.get('code') or ''} · {c['customer_type']}</font>", h1)
        )
        story.append(Paragraph(_sym(f"KYC {c['kyc']} · Sales {c['sales']} · Phone {c.get('phone') or '—'}"), body))
        cols = [("flat", "Flat", T), ("booking", "Booking", T), ("agreement", "Agreement", T)]
        cols += [] if ao else [("deal_value", "Total deal", M), ("p5_mode", "P5 mode", M)]
        cols += [("agreement_value", "Agreement value (Account + GST)", M), ("billed", "Billed", M), ("received", "Received", M),
                 ("due", "Balance due", M), ("advance", "Advance", M)]  # fmt: skip
        money = {i for i, x in enumerate(cols) if x[2] == M}
        story.append(Paragraph("Bookings", h2))
        story.append(_tbl([x[1] for x in cols], [[b.get(k) if kd == M else _fmt(b.get(k), kd) for k, _, kd in cols]
                                                 for b in c["bookings"]], money=money, size=7))  # fmt: skip
        tl = lines.get(c["customer_id"]) or []
        story.append(Paragraph(f"Bills and receipts ({len(tl)})", h2))
        if tl:
            story.append(_tbl(["Date", "Line", "Ref", "Bill", "Received", "Balance"],
                              [[x["date"], x["_d"]["title"].split(" ")[0], x.get("ref") or "—", x["bill"], x["received"],
                                x["balance"]] for x in tl], money={3, 4, 5}, size=7))  # fmt: skip
        story.append(
            Paragraph(
                _sym(f"Balance due {inr(c['due'])} · Advance held {inr(c['advance'])} · Net position {inr(c['net'])}"),
                body,
            )
        )
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return buf.getvalue(), seen[0]
