# Q-1581: error-code coverage (AP-W1-r1)

- Routes scanned: all **64** `/api/owner-app/v1` paths (87 operations), 1378 backend functions reached (call graph from `routers/owner_app*.py` + `server.py`, read only; `qa/apw1/reachable_codes.py`).
- Codes those routes can return: **97**. Hand-written: **97** — **100 %**.
- Any other code (185 registry codes the owner-app routes do not return): "That did not go through." + the server's own message.
- The 203 generated texts are removed.

| Code | HTTP | App text | Raised in (first) |
|---|---|---|---|
| ACCOUNT_ZERO | 422 | The Account amount cannot be zero. The agreement needs a value. | `services.price_model:_split` |
| ALREADY_DEMANDED | 409 | This charge is already billed. Nothing was changed. | `routers.bookings:demand_other_charge` |
| ALREADY_SIGNED | 409 | The agreement is already marked signed. Use Correct signed date to change it. | `routers.bookings:mark_agreement_signed` |
| AREA_MISSING | 422 | Add the saleable area for these flats first. | `services.price_model:line_amount` |
| BAD_DRILL | 422 | This detail view is out of date. Open the report again. | `services.owner_app_drill:refused` |
| BAD_FILTER | 422 | Some filters are no longer valid. Reset them and try again. | `routers.owner_app_books:history_filters` |
| BAD_PARAM | 400 | This page is out of date. Go back and start again. | `routers.history:list_history` |
| BOOKING_BUSY | 409 | Someone else is changing this booking. Try again in a moment. | `services.booking_lock:booking_lock` |
| BOOKING_NOT_ACTIVE | 409,422 | This booking is not active, so this cannot be done. | `routers.bookings:_cancel_booking` |
| BUCKET_EXCEEDS_AGREED | 409 | This is more than the agreed amount. Revise the agreement first. | `routers.payments:_cap_error` |
| CASH_INSUFFICIENT | 422 | There is not enough P5 money in hand to pay this refund. | `services.money_ops:pay_refund` |
| CHARGE_EXCEEDS_TOTAL | 409 | This is more than the charge's total. | `routers.payments:_check_cap` |
| COMPANY_SUSPENDED | 401,403 | This company is suspended. Contact support. | `deps:get_current_user` |
| CONFLICT_RETRY | 409 | Two changes met at the same moment. Try again. | `server:unhandled_exc_handler` |
| COST_NOT_SET | 409 | This flat has no cost yet. Set it on the website first. | `routers.bookings:_transfer_price` |
| CROSS_PROJECT_SWAP | 422 | A swap works only between bookings of the same project. | `routers.bookings:swap_bookings` |
| DB_TIMEOUT | 503 | The server took too long. Try again. | `server:unhandled_exc_handler` |
| DISCOUNT_TOO_HIGH | 422 | The discount is more than the flat's value. | `services.price_model:_discount` |
| DOCUMENT_VOIDED | 409 | This document was cancelled. | `routers.docgen:share` |
| DUPLICATE | 409 | One with the same name or code already exists. | `server:unhandled_exc_handler` |
| DUPLICATE_PAN | 409 | This PAN is already on another customer. | `routers.customers:_dup_check` |
| DUPLICATE_PHONE | 409 | This phone number is already on another customer. | `routers.customers:_dup_check` |
| EXPORT_LIMIT | 429 | Too many exports at once. Try again in a few minutes. | `routers.exports:start_export` |
| FILE_SIGNATURE_MISMATCH | 415 | This file is not what its name says. Choose another file. | `routers.files:_verify` |
| FILE_TOO_LARGE | 413 | This file is too large. | `routers.files:check_init` |
| FILE_TYPE_NOT_ALLOWED | 415 | This type of file is not allowed. | `routers.files:_verify` |
| FLAT_HELD_BY_OTHER | 409 | Someone else is holding this flat. | `routers.bookings:create_booking` |
| FLAT_NOT_AVAILABLE | 409 | This flat is no longer available. | `routers.bookings:create_booking` |
| FLAT_NOT_SALEABLE | 409 | This flat is not for sale. | `routers.bookings:create_booking` |
| FORBIDDEN | 403 | You do not have permission to do this. | `routers.bookings:correct_agreement_signed` |
| HOLD_EXPIRY_PAST | 422 | The hold must end in the future. | `routers.inventory:_expiry` |
| HOLD_EXPIRY_REQUIRED | 422 | Choose when the hold ends. | `routers.inventory:_expiry` |
| IDEMPOTENCY_IN_PROGRESS | 409 | Your last tap is still being saved. Checking… | `routers.owner_app_writer:_replay` |
| IDEMPOTENCY_KEY_REQUIRED | 428 | The app could not send this safely. Update the app. | `deps:require_idempotency_key` |
| IDEMPOTENCY_MISMATCH | 422 | This was already sent with different details. Start again. | `routers.owner_app_writer:_replay` |
| IMAGE_TOO_LARGE | 422 | This picture is too large. Choose a smaller one. | `services.image_guard:check_pixels` |
| INTERNAL_ERROR | 500 | Something went wrong on the server. Try again. | `server:unhandled_exc_handler` |
| INVALID_AUDIENCE | 401 | This sign-in is not valid here. Link the phone again. | `deps:access_payload` |
| INVALID_CHARGE_TYPE | 400 | This charge type does not exist. | `routers.bookings:_charge_lines` |
| INVALID_CO_APPLICANT | 400 | This co-applicant was not found. | `routers.bookings:create_booking` |
| INVALID_CREDENTIALS | 400,401 | Wrong company code, phone or PIN. | `routers.owner_app:<module>` |
| INVALID_TOKEN | 401 | Your session ended. Open the app again. | `deps:access_payload` |
| LINK_CHANGED | 409 | This phone link has changed. Refresh and try again. | `routers.owner_app:_get` |
| LINK_EXPIRED | 409,410 | This link request expired. Start again. | `routers.owner_app:approve` |
| LINK_PENDING | 401 | Waiting for the Owner to approve this phone. | `routers.owner_app:poll_link` |
| LINK_REVOKED | 401,410 | This phone is no longer linked. | `routers.owner_app:<module>` |
| LOCKED | 423,409 | The company is locked. | `deps:access_payload` |
| NOT_ALLOWED | 403,409 | You do not have access to this. | `routers.owner_app:drill` |
| NOT_CLEARED | 409 | Only cleared payments can be reversed. | `routers.payments:reverse_payment` |
| NOT_FOUND | 404 | Not found. It may have been removed. | `deps:ensure_project_access` |
| NOT_PENDING | 409 | This is no longer waiting for a decision. | `routers.payments:bounce_payment` |
| NOT_SIGNED | 409 | The agreement is not marked signed yet. | `routers.bookings:correct_agreement_signed` |
| NO_CHANGE | 409 | Nothing to change. It is already like that. | `routers.owner_app_holds:hold` |
| NO_CHANGES | 400 | Nothing was changed. | `routers.customers:update_customer` |
| NO_OWNER | 400,409 | The Owner's account was not found. | `routers.owner_app:report_health` |
| OWNER_ONLY | 403 | Only the Owner can do this. | `routers.owner_app:owner` |
| OWNER_OR_SUPER_ADMIN_ONLY | 403 | Only the Owner or a Super Admin can do this. | `routers.owner_app:boss` |
| P5_MISSING | 422 | Enter the P5 mode amount. Zero is allowed. | `services.price_model:_split` |
| PARKING_NOT_AVAILABLE | 409 | Some parking slots are not available. | `routers.bookings:create_booking` |
| PART_HASH_MISMATCH | 422 | Part of the upload was damaged. Sending it again. | `routers.files:upload_part` |
| PENDING_PAYMENTS | 409 | Clear or bounce the pending cheques on this booking first. | `routers.bookings:_cancel_booking` |
| PENDING_WOULD_EXCEED_CAP | 200 | With the payments still pending, this would go over the agreed amount. | `routers.payments:_headroom_warnings` |
| PERMISSION_DENIED | 403 | You do not have permission to do this. | `deps:require_any` |
| PIN_LOCKED | 423 | Too many wrong PINs. The PIN is locked for now. | `routers.owner_app:ask_link` |
| PIN_REQUIRED | 401 | Enter your PIN to confirm. | `routers.owner_app_bookings:consume_pin` |
| PLAN_NOT_APPLICABLE | 409 | This payment plan is not set up for this tower. | `routers.bookings:create_booking` |
| PLATFORM_ONLY | 403 | This can only be done by the platform team. | `deps:get_current_user` |
| PLATFORM_OWNER_ONLY | 403 | This can only be done by the platform team. | `deps:get_current_user` |
| PRICE_CHANGED | 409 | The price has changed. Check it and confirm again. | `services.price_model:check_locked` |
| PRICE_REQUIRED | 422 | Enter the price for this flat. | `routers.bookings:create_booking` |
| QUERY_TIMEOUT | 503 | The server took too long. Try again. | `server:unhandled_exc_handler` |
| RATE_LIMITED | 429 | Too many changes in a minute. Waiting, then trying again. | `deps:enforce_rate_limit` |
| REFUND_NOT_PENDING | 409 | This refund is already paid or closed. | `services.money_ops:pay_refund` |
| REPORT_NOT_FOUND | 404 | This report is not available. | `routers.owner_app:drill` |
| SAME_FLAT | 400 | The booking is already on this flat. Pick another flat. | `routers.bookings:transfer_booking` |
| SELF_APPROVAL | 403 | You cannot approve your own waiver request. | `routers.waivers:_approve_locked` |
| SESSION_ENDED | 401 | Your session ended. Open the app again. | `deps:get_current_user` |
| SETUP_IN_PROGRESS | 401,403 | The company is still being set up. Try again later. | `deps:get_current_user` |
| SLOT_TAKEN | 409 | This parking slot was just given to another flat. | `routers.pricing:_attach_slots` |
| SLOW_DOWN | 429 | The server is busy. Trying again shortly. | `routers.owner_app:_ip_limit` |
| SPLIT_MISMATCH | 422 | P5 mode and Account must add up to the total before GST. | `services.price_model:_split` |
| STATUS_LOCKED | 409 | This is controlled by the booking and cannot be changed here. | `routers.pricing:_attach_slots` |
| STATUS_NOT_MANUAL | 409 | This status is set by the booking and cannot be set by hand. | `services.flat_status:change` |
| STORAGE_ERROR | 502 | File storage is not answering. Try again later. | `routers.files:_storage_errors` |
| TEST_SINK_REFUSED | 400 | Test addresses are not allowed here. | `services.company_signup:send_email` |
| TOKEN_EXPIRED | 401 | Your session ended. Open the app again. | `deps:access_payload` |
| TOO_LARGE | 413 | This is too large to open on the phone. Open it on the website. | `routers.owner_app_documents:request_document` |
| TOO_MANY_LINKED | 409 | You already have 3 linked phones. Unlink one first. | `routers.owner_app:approve` |
| TOO_MANY_PENDING | 409 | You already have 3 phones waiting for approval. | `routers.owner_app:ask_link` |
| UNAUTHENTICATED | 401 | Your session ended. Open the app again. | `deps:access_payload` |
| UNDO_EXPIRED | 410 | It is too late to undo this. | `routers.owner_app_holds:undo` |
| UPLOAD_INCOMPLETE | 409 | Part of the upload is missing. Sending it again. | `routers.files:_part` |
| USER_INACTIVE | 401 | This login is not active. | `deps:get_current_user` |
| VALIDATION_ERROR | 422 | Some details are missing or not valid. | `routers.bookings:_charge_lines` |
| VERSION_CONFLICT | 409 | Someone else changed this. Reload and try again. | `routers.bookings:_cancel_booking` |
| WAIVER_OVER_OPEN | 409 | The waiver is more than what is open today. Reject it and request again. | `routers.waivers:_approve` |
| WAIVER_STATE | 409 | This waiver was already decided. Pull down to see its state. | `routers.waivers:_approve` |

Other codes → `That did not go through. <server message>`: ACCOUNT_LOCKED, ACTIVE_BOOKING, ALREADY, ALREADY_ACTIVE, ALREADY_ASKED, ALREADY_COMPLETED, ALREADY_DECIDED, ALREADY_DONE, ALREADY_FAMILY, ALREADY_INACTIVE, ALREADY_PRICED, ALREADY_REVERSED, ALREADY_RUNNING, ALREADY_VOIDED, AREA_HIERARCHY, BACKUP_FAILED, BACKUP_RUNNING, BAD_CODE, BAD_LOCK_CODE, BAD_PHONE, BAD_PHOTO, BAD_PIN, BAD_UNLOCK_CODE, BELOW_PAID, BOOKS_BUSY, CANNOT_REOPEN, CLOSED, CODE_EXPIRED, CODE_LOCKED, CODE_TAKEN, CODE_WRONG, CONFIRM_CODE_CHANGE, CONFIRM_MISMATCH, CONFIRM_REQUIRED, CREATE_FAILED, CSRF_REQUIRED, DEMO_LOGIN_DISABLED, DEMO_ONLY, DISK_LOW, DOCS_BUILD_FAILED, DUPLICATE_CODE, DUPLICATE_EMAIL, DUPLICATE_FLAT, DUPLICATE_NAME, DUPLICATE_SLUG, EMAIL_TAKEN, EMPTY_CSV, EXPORT_EXPIRED, EXPORT_LINK_INVALID, FILE_FORBIDDEN, FILE_LINK_INVALID, FILE_RETAINED, FILE_SOURCE_MISSING, FLATS_NOT_AVAILABLE, FLOOR_NOT_IN_TOWER, FLOOR_OUT_OF_RANGE, FLOOR_PLAN_GAP, GATE_DISABLED, GRANT_ESCALATION, HAS_LIVE_BOOKING, HAS_PAYMENTS, HOME_COMPANY, IDEMPOTENCY_KEY_REUSED, IDEMPOTENT_SECRET_REPLAY, IMMUTABLE, INSUFFICIENT_CASH, INVALID_AMENITY, INVALID_AREA_TYPE, INVALID_BANK_ACCOUNT, INVALID_BLOCK_TYPE, INVALID_FLAT_TYPE, INVALID_FLOOR_PLAN, INVALID_MILESTONE_TEMPLATE, INVALID_PERMISSION, INVALID_PLC_TYPE, INVALID_POSITIONS, INVALID_REFRESH_TOKEN, INVALID_ROLE, INVALID_ROOM_TYPE, INVALID_SCOPE, INVALID_SPEC_ITEM, INVALID_STATE, INVALID_TEAM, IN_USE, KYC_CONFLICT, LAST_SUPER_ADMIN, LEAD_CONVERTED, LEGACY_GONE, LINEAGE_CONFLICT, LINK_INVALID, MERGED, MERGE_DONE, MERGE_IN_PROGRESS, MERGE_STATE, MERGE_TIEOUT, MFA_ENABLED, MFA_INVALID, MISSING_STAGES, NOTHING_TO_RAISE, NOTHING_TO_UNDO, NOT_ACTIVE, NOT_AVAILABLE, NOT_CONFIGURED, NOT_DRAFT, NOT_READY, NOT_TEST_DATA, NOT_VOIDED, NO_BACKUP, NO_BROCHURE, NO_COMPANY_CONTEXT, NO_DEFAULTS, NO_DOC_NUMBER, NO_OVERDUE, NO_PHONE, NO_PIN, NO_ROLE, NO_SUCH_COMPANY_CODE, OPENING_EXISTS, PASSWORD_CHANGE_REQUIRED, PASSWORD_REUSED, PAYLOAD_TOO_LARGE, PHONE_HAS_LOGIN, PHOTO_SOURCE_MISSING, PHRASE_MISMATCH, PIN_LIMIT, PIN_MISMATCH, PIN_REUSED, PLAN_LOCKED, PLAN_ONE_TOWER, PLAN_STAGES_MISSING, REFRESH_TOKEN_EXPIRED, REFRESH_TOKEN_REUSED, REQUEST_PENDING, REQUEST_TIMEOUT, RESEED_RUNNING, RULE_PROPORTIONAL, SALEABLE_REQUIRED, SCOPE_ESCALATION, SELF_ACCESS_CHANGE, SELF_DEACTIVATE, SELF_ESCALATION, SENSITIVE_DOCUMENT, SEQUENCE_LOCKED, SHED, SIGNUP_IP_LIMIT, SIGN_IN_REFUSED, SITE_REPORTS_BUSY, SITE_REPORTS_CLOSED, SITE_REPORTS_DOWN, SITE_REPORTS_KEY_REFUSED, SITE_REPORTS_NOT_CONNECTED, SITE_REPORTS_NO_ACCESS, SITE_REPORTS_NO_REPORT, SITE_REPORTS_NO_SITE, SITE_REPORTS_SETUP, SLOT_FULL, SLOT_UNAVAILABLE, STAGE_COMPLETED, STAGE_COMPLETED_LOCKED, STAGE_IN_USE, STAGE_LOCKED, STAGE_NOT_FOUND, STAGE_NOT_IN_PLAN, STAGE_PLAN_EXISTS, STAGE_PLAN_REQUIRED, STALE_PHOTOS, STATE_FINAL, STORAGE_REJECTED, STORAGE_UNAVAILABLE, STORAGE_WRONG_FOLDER, SUPABASE_NOT_CONFIGURED, SUPABASE_SMOKE_PENDING, SUPER_ADMIN_ONLY, SUPER_ADMIN_UNRESTRICTABLE, SYSTEM_ROLE, TOKEN_REUSE, TOO_MANY_ROWS, TOWER_NOT_IN_PROJECT, UNDO_BLOCKED_BY_PAYMENTS, UNKNOWN_PARAM, UNSUPPORTED_MEDIA, USE_CONVERT, VISITS_DISABLED, WEAK_PIN, WRONG_PASSWORD
