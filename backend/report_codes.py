"""B1b REQ-907: the per-report ("own") codes. Static so permissions.py stays light; tests/test_b1b_reports.py checks it
matches the Powerful SECTIONS and the classic v3 REGISTRY (P5-gated reports get no own code: P5 rules unchanged)."""

POWERFUL = [
    ("FIN-1", "Money Position"),
    ("FIN-2", "Collections"),
    ("FIN-3", "Dues & Ageing"),
    ("FIN-4", "GST Register"),
    ("FIN-5", "Forecast"),
    ("CUS-1", "Customer 360 Statement Book"),
    ("CUS-2", "Payment Behaviour Scorecard"),
    ("CUS-3", "Today's Collection Call List"),
    ("CUS-4", "KYC & Documents Readiness"),
    ("CUS-5", "Cancellations, Transfers, Refunds & Waivers"),
    ("INV-1", "Flat Status Board"),
    ("INV-2", "Unsold Stock & Price List"),
    ("INV-3", "Flat-type Mix & Rate Realisation"),
    ("INV-4", "Holds, Blocks & Landowner Units"),
    ("INV-5", "Parking & Add-ons"),
    ("PRJ-1", "Project Snapshot"),
    ("PRJ-2", "Construction vs Billing"),
    ("PRJ-3", "Next Demands Forecast"),
    ("PRJ-4", "Tower & Project Comparison"),
    ("PRJ-5", "Milestones & Delays"),
    ("ENQ-1", "Inquiry Funnel"),
    ("ENQ-2", "Source Performance"),
    ("ENQ-3", "Follow-up Discipline & Response Time"),
    ("ENQ-4", "Site Visits & Conversion"),
    ("ENQ-5", "Team Pipeline, Lead Ageing & Lost Reasons"),
    ("SAL-1", "Booking Register"),
    ("SAL-2", "Sales Summary & Velocity"),
    ("SAL-3", "Discounts & Price Changes"),
    ("SAL-4", "Sales Team Performance"),
    ("SAL-5", "Booking Health"),
]
CLASSIC = [
    ("customer-status", "Customer status"),
    ("customer-statement", "Customer statement"),
    ("customer-ageing", "Overdue & ageing by customer"),
    ("advance-holders", "Advance holders"),
    ("call-list", "Collection call list"),
    ("kyc-pending", "KYC, agreement & documents pending"),
    ("payment-behaviour", "Payment behaviour"),
    ("customer-directory", "Customer directory"),
    ("cancelled-customers", "Cancelled & transferred customers"),
    ("collections", "Collections"),
    ("day-book", "Day book — Roznamcha"),
    ("bank-receipts", "Bank-wise receipts"),
    ("cheques", "Cheque register"),
    ("bills-vs-collection", "Bills vs Collection"),
    ("outstanding", "Outstanding & ageing"),
    ("other-charges", "Other charges & GST"),
    ("receivables-forecast", "Receivables forecast"),
    ("waivers", "Waivers & credit notes"),
    ("booking-register", "Booking register"),
    ("sales-summary", "Sales summary"),
    ("discount-register", "Discount register"),
    ("plan-position", "Plan & stage position"),
    ("agreements", "Agreements pending / signed"),
    ("cancellations", "Cancellations & refunds"),
    ("transfers", "Transfers, revisions & plan changes"),
    ("sales-team", "Sales team performance"),
    ("realised-rate", "Realised rate"),
    ("booking-health", "Booking health"),
    ("project-statement", "Project statement"),
    ("inventory-status", "Inventory status"),
    ("stacking-plan", "Stacking plan"),
    ("price-list", "Price list & unsold stock value"),
    ("hold-register", "Hold register"),
    ("landowner", "Landowner & masked units"),
    ("parking", "Parking inventory"),
    ("construction-vs-plan", "Construction vs plan"),
    ("stage-bills", "Stage bills by tower"),
    ("sales-velocity", "Sales velocity"),
    ("lead-funnel", "Lead funnel"),
    ("lead-register", "Lead register"),
    ("source-performance", "Source performance"),
    ("follow-ups", "Follow-ups due & missed"),
    ("visit-register", "Site visit register"),
    ("visit-conversion", "Site visit conversion"),
    ("lost-leads", "Lost leads & reasons"),
    ("response-time", "Response time"),
    ("team-pipeline", "Team pipeline"),
    ("lead-ageing", "Lead ageing"),
    ("service-sla", "Service requests & SLA"),
]


def powerful_code(code: str) -> str:
    return f"reports.{code.lower().replace('-', '')}.view"


def classic_code(key: str, action: str = "view") -> str:
    return f"reports.r_{key.replace('-', '_')}.{action}"


UNIVERSAL = "reports.universal.view"
FEATURES = {
    **{powerful_code(c).split(".")[1]: (f"{c} {n} (this report only)", ["view"]) for c, n in POWERFUL},
    **{classic_code(k).split(".")[1]: (f"{t} (this report only)", ["view", "export"]) for k, t in CLASSIC},
    "universal": ("Universal reports (this report only)", ["view"]),
}
OWN_CODES = {f"reports.{f}.{a}" for f, (_l, acts) in FEATURES.items() for a in acts}
