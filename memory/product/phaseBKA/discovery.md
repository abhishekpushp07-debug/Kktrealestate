# BKA discovery (read-only, 2026-12-12): the website booking module map, for the app booking pockets C1–C5

Source: explore_agent, read-only. Paths are under /app/backend (routers/…) and /app/frontend/src.

- **Wizard:** `pages/BookingWizard.jsx`, 3 steps: Who → Price & Plan → Confirm. It opens from Flat→Book or Customer→New booking.
  - Components: PriceCard3J, SetFlatPrice, CashInAgreementDialog, UnitGrid, BreakdownCard, KycSlots, usePeople.
- **Calls in order:**
  1. GET /projects
  2. GET /blocks/{id}/grid?bookable_for=&with_unavailable=true (blocks.py:621)
  3. GET /flats/{id}
  4. GET /parking, POST /parking/{slot}/detach|attach (pricing.py:776/798)
  5. GET /customers, /customers/check-duplicate, POST /customers (`sales.customer.create`), PATCH /customers/{id}; KYC through the files/media routes
  6. GET /settings/bookings
  7. GET /flat-cost/{flat} and POST /flat-cost/{flat}/price (cost_ready is required; it's set by the masters PUT)
  8. POST /bookings/breakdown-preview (bookings.py:1869)
  9. POST /bookings (bookings.py:312)
- **Create rules:**
  - Rights and scope: `sales.booking.create`; `ensure_project_access`.
  - Flat state:
    - Available or Hold only (`FLAT_NOT_AVAILABLE`);
    - `FLAT_NOT_SALEABLE`;
    - masked flats show as Sold without `inventory.real_status.view`;
    - `FLAT_HELD_BY_OTHER` unless the hold is for this customer, is the user's own, or the user has `sales.hold.release`.
  - Price:
    - a price is required (`PRICE_REQUIRED`) and the server recomputes it (`flat_cost.price_for`, `services/price_booking.py`);
    - `COST_NOT_SET`;
    - a discount below list needs `discount_reason`;
    - `cash_in_agreement` holds the P5-mode/Account split (`services/cash_in_agreement.py`).
  - Plan:
    - `payment_plan_id` is optional; otherwise the first of `applicable_plans`;
    - `PLAN_NOT_APPLICABLE`.
  - Co-applicants:
    - embedded co-applicants are deduped by name+phone (idempotent);
    - `co_applicant_customer_ids` are validated.
  - Other fields: broker is free-text `broker_name`; `lead_id` converts a lead; `sales_user_id`, `parking_slot_ids`, `booking_date` ≤ today, `remarks`.
  - Concurrency:
    - `@transactional`, `booking_series.serial(company)` + `unit_of_work`;
    - an atomic flat claim gives 409 "was just taken";
    - rollback compensators.
  - Numbering: gap-free `insert_numbered` as the last write.
  - There is **no idempotency key on booking create** (the app route must add one).
  - Side effects:
    - `rebuild()` ledger/demands;
    - CIA.audit, `write_audit` booking.create, the flat status audit, lead stage_history;
    - `after_commit.defer(auto_register allotment/cost_sheet/schedule)`.
- **Inventory read:**
  - GET /projects, /blocks, /flats, /blocks/{id}/grid, /inventory/summary, /inventory/flat-card/{flat}, /inventory/definitions (`masters.project.view`).
  - Holds: POST /inventory/status (`inventory.hold.create|release`, `inventory.block.set`).
  - Media:
    - project photos/cover live in the projects doc (/projects/{id}/photos, cover); files go through /media (signed upload, /media/v/{id}/{name});
    - CMS /projects/{id}/website;
    - **no per-tower/per-flat photo, floor plan or walkthrough fields exist** (read the CMS schemas before C1).
- **Post-booking:**
  - GET /bookings/{id} (`sales.booking.view`), /actions, /bundle, /plan-timeline, /ledger (`finance.ledger.view`), /cash-band (P5), /cancellation-preview, /refunds.
  - Cancel (`sales.booking.cancel`), transfer, swap, complete, agreement-signed.
  - Payments:
    - POST /payments (`finance.payment.create` + a mandatory Idempotency-Key, under booking_lock);
    - the mode decides the share (CASH = P5 share, else Account); `P5_NOT_FOR_ACCOUNT`, `SHARE_MISMATCH`;
    - GST/other charges are Account only;
    - non-cash modes need a bank account and a reference;
    - payment_date ≥ booking_date;
    - receipt numbers are gap-free via doc_series.
  - PDFs (pdfs.py):
    - receipt.pdf (`finance.receipt.download`);
    - the demand letter.pdf (`finance.demand.export`);
    - statement.pdf (`finance.ledger.export`);
    - cost-sheet.pdf and allotment.pdf (`sales.booking.export`).
  - docgen: `documents.document.*`.
- **Masters (website-only):** projects, blocks, flats, floors, flat_cost (`masters.flat.*`), pricing setup, rate cards, milestones/plans, parking, /master/* (charge types, payment modes, bank accounts, hold reasons), project_setup, CMS. Customers are CRM, not masters, so they're in scope for the app.
- **Rights plumbing:**
  - `permissions.canonical`, `deps.require/require_any(fresh)`, `rbac.resolve`;
  - `ensure_project_access`, `has_full_scope`, `project_scope_filter`;
  - `staff_auth.is_owner`; the P5 perm is `reports.cash_vs_account.view`.
- **Owner-app auth:**
  - the `device` dependency gives the link + the website user (fresh rights via `access_of` → `rbac.resolve`); `web_user(user)` gives the user as `get_current_user` sees it;
  - write routes must check `web_user(user)["permissions"]` + `ensure_project_access` (a `require()` dependency can't be reused directly);
  - the `reader` limit is 120/min per key; TURN/COLD gates.
