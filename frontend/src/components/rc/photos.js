// RC-r2 REQ-829: the one map from card key to its related photo (/brand/cards/<slug>.webp), with a fallback per group.
// "slug@wide" shows the whole photo instead of a closer crop.
export const PHOTO_OF = {
  // Customers
  "customer-status": "family",
  "customer-directory": "family",
  "customer-statement": "ledger",
  "customer-ageing": "hourglass",
  "advance-holders": "money",
  "call-list": "phone",
  "kyc-pending": "kyc",
  "payment-behaviour": "medal",
  "service-sla": "service",
  "cancelled-customers": "refund",
  // Finance
  collections: "money",
  "cash-vs-account": "money",
  "bills-vs-collection": "money",
  "day-book": "ledger",
  "bank-receipts": "bank",
  cheques: "cheque",
  outstanding: "hourglass",
  "other-charges": "gst",
  "receivables-forecast": "forecast",
  waivers: "pricetag",
  // Bookings
  "booking-register": "keys",
  "hold-register": "keys",
  "booking-health": "keys",
  "sales-summary": "forecast",
  "discount-register": "pricetag",
  "realised-rate": "pricetag",
  "plan-position": "construction",
  agreements: "agreement",
  transfers: "agreement",
  cancellations: "refund",
  "sales-team": "medal",
  // Project & inventory
  "project-statement": "aerial",
  "inventory-status": "tower",
  "stacking-plan": "tower",
  "price-list": "pricetag",
  landowner: "land",
  parking: "parking",
  "construction-vs-plan": "construction",
  "stage-bills": "construction",
  "sales-velocity": "forecast",
  // Leads
  "lead-funnel": "leads",
  "lead-register": "leads",
  "source-performance": "leads",
  "lost-leads": "leads",
  "follow-ups": "phone",
  "visit-register": "visit",
  "visit-conversion": "visit",
  "response-time": "hourglass",
  "lead-ageing": "hourglass",
  "team-pipeline": "medal",
  // Control room
  activity: "control",
  "data-quality": "control",
  // Universal group cards
  "uni:finance": "money",
  "uni:inventory": "tower",
  "uni:project": "aerial",
  "uni:company": "aerial@wide",
  "uni:customer": "family",
  "uni:company-summary": "ledger",
  "uni:tower-complete": "construction",
  "uni:dues-list": "hourglass",
  "uni:method-analysis": "bank",
  // Reports hub entries and Powerful
  "powerful-entry": "ledger",
  "FIN-1": "money",
  "FIN-2": "bank",
  "FIN-3": "hourglass",
  "FIN-4": "gst",
  "FIN-5": "forecast",
  "CUS-1": "ledger",
  "CUS-2": "medal",
  "CUS-3": "phone",
  "CUS-4": "kyc",
  "CUS-5": "refund",
};

const GROUP_PHOTO = {
  Customers: "family",
  Finance: "money",
  Bookings: "keys",
  "Project & inventory": "tower",
  Leads: "leads",
  "Control room": "control",
  Universal: "aerial",
  Financials: "money",
};

export function photoFor(key, group) {
  const [slug, mode] = (PHOTO_OF[key] || GROUP_PHOTO[group] || "tower").split("@");
  return { src: `/brand/cards/${slug}.webp`, wide: mode === "wide" };
}
