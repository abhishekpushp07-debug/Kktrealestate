# Q-1581: error-code coverage

Registry codes: 282 (backend/errors.py) + owner-app extras: 5. Codes without plain-English text: **0**.

| Code | HTTP | Source | App text |
|---|---|---|---|
| ACCOUNT_LOCKED | 423 | derived | Not possible: account locked. |
| ACCOUNT_ZERO | 422 | derived | Not possible: account zero. |
| ACTIVE_BOOKING | 409 | derived | Not possible: active booking. |
| ALREADY | 409 | derived | This is already. |
| ALREADY_ACTIVE | 409 | derived | This is already active. |
| ALREADY_ASKED | 409 | derived | This is already asked. |
| ALREADY_COMPLETED | 409 | derived | This is already completed. |
| ALREADY_DECIDED | 409 | derived | This is already decided. |
| ALREADY_DEMANDED | 409 | derived | This is already demanded. |
| ALREADY_DONE | 409 | hand | This was already done. |
| ALREADY_FAMILY | 409 | derived | This is already family. |
| ALREADY_INACTIVE | 409 | derived | This is already inactive. |
| ALREADY_PRICED | 409 | derived | This is already priced. |
| ALREADY_REVERSED | 409 | hand | This payment was already reversed. |
| ALREADY_RUNNING | 409 | hand | This is already running. Wait for it to finish. |
| ALREADY_SIGNED | 409 | derived | This is already signed. |
| ALREADY_VOIDED | 409 | derived | This is already voided. |
| AREA_HIERARCHY | 422 | derived | Not possible: area hierarchy. |
| AREA_MISSING | 422 | derived | Area is missing. |
| BACKUP_FAILED | 503 | derived | Not possible: backup failed. |
| BACKUP_RUNNING | 409 | derived | Not possible: backup running. |
| BAD_CODE | 422 | derived | The code is not valid. |
| BAD_DRILL | 422 | derived | The drill is not valid. |
| BAD_FILTER | 422 | hand | Some filters no longer exist. Reset them. |
| BAD_LOCK_CODE | 422 | derived | The lock code is not valid. |
| BAD_PARAM | 400 | hand | Something in the request is not valid. |
| BAD_PHONE | 422 | derived | The phone is not valid. |
| BAD_PHOTO | 422 | derived | The photo is not valid. |
| BAD_PIN | 422 | hand | Wrong PIN. |
| BAD_UNLOCK_CODE | 422 | derived | The unlock code is not valid. |
| BELOW_PAID | 409 | derived | Not possible: below paid. |
| BOOKING_BUSY | 409 | hand | This booking is being changed right now. Try again. |
| BOOKING_NOT_ACTIVE | 409,422 | hand | This booking is not active. |
| BOOKS_BUSY | 429 | hand | Books are busy right now. Try again in a moment. |
| BUCKET_EXCEEDS_AGREED | 409 | derived | Not possible: bucket exceeds agreed. |
| CANNOT_REOPEN | 409 | derived | Not possible: cannot reopen. |
| CASH_INSUFFICIENT | 422 | hand | Not enough cash for this. |
| CHARGE_EXCEEDS_TOTAL | 409 | derived | Not possible: charge exceeds total. |
| CLOSED | 409 | derived | Not possible: closed. |
| CODE_EXPIRED | 410 | derived | Not possible: code expired. |
| CODE_LOCKED | 409 | derived | Not possible: code locked. |
| CODE_TAKEN | 409 | derived | Not possible: code taken. |
| CODE_WRONG | 400 | derived | Not possible: code wrong. |
| COMPANY_SUSPENDED | 401,403 | hand | This company is suspended. |
| CONFIRM_CODE_CHANGE | 409 | derived | Not possible: confirm code change. |
| CONFIRM_MISMATCH | 422 | derived | Not possible: confirm mismatch. |
| CONFIRM_REQUIRED | 400 | derived | Confirm is required. |
| CONFLICT_RETRY | 409 | hand | Someone else changed this at the same moment. Try again. |
| COST_NOT_SET | 409 | hand | The cost is not set yet. |
| CREATE_FAILED | 500 | derived | Not possible: create failed. |
| CROSS_PROJECT_SWAP | 422 | derived | Not possible: cross project swap. |
| CSRF_REQUIRED | 403 | derived | Security is required. |
| DB_TIMEOUT | 503 | hand | The server took too long. Try again. |
| DEMO_LOGIN_DISABLED | 401 | derived | Not possible: demo login disabled. |
| DEMO_ONLY | 403 | derived | Not possible: demo only. |
| DISCOUNT_TOO_HIGH | 422 | derived | Not possible: discount too high. |
| DISK_LOW | 507 | derived | Not possible: disk low. |
| DOCS_BUILD_FAILED | 500 | derived | Not possible: docs build failed. |
| DOCUMENT_VOIDED | 409 | derived | Not possible: document voided. |
| DUPLICATE | 409 | hand | This already exists. |
| DUPLICATE_CODE | 409 | derived | This code already exists. |
| DUPLICATE_EMAIL | 409 | derived | This email already exists. |
| DUPLICATE_FLAT | 409 | derived | This flat already exists. |
| DUPLICATE_NAME | 409 | derived | This name already exists. |
| DUPLICATE_PAN | 409 | hand | This PAN is already used. |
| DUPLICATE_PHONE | 409 | hand | This phone number is already used. |
| DUPLICATE_SLUG | 409 | derived | This slug already exists. |
| EMAIL_TAKEN | 409 | derived | Not possible: email taken. |
| EMPTY_CSV | 422 | derived | Not possible: empty CSV. |
| EXPORT_EXPIRED | 410 | hand | This file has expired. Prepare it again. |
| EXPORT_LIMIT | 429 | hand | Too many exports right now. Try again later. |
| EXPORT_LINK_INVALID | 401,403 | derived | Not possible: export link invalid. |
| FILE_FORBIDDEN | 403 | derived | Not possible: file forbidden. |
| FILE_LINK_INVALID | 401,403 | derived | Not possible: file link invalid. |
| FILE_RETAINED | 409 | derived | Not possible: file retained. |
| FILE_SIGNATURE_MISMATCH | 415 | derived | Not possible: file signature mismatch. |
| FILE_SOURCE_MISSING | 404 | derived | File source is missing. |
| FILE_TOO_LARGE | 413 | hand | This file is too large. |
| FILE_TYPE_NOT_ALLOWED | 415 | hand | This kind of file is not allowed. |
| FLATS_NOT_AVAILABLE | 409 | hand | Some flats are not available. |
| FLAT_HELD_BY_OTHER | 409 | hand | Someone else is holding this flat. |
| FLAT_NOT_AVAILABLE | 409 | hand | This flat is not available. |
| FLAT_NOT_SALEABLE | 409 | derived | Not possible: flat not saleable. |
| FLOOR_NOT_IN_TOWER | 422 | derived | Not possible: floor not in tower. |
| FLOOR_OUT_OF_RANGE | 422 | derived | Not possible: floor out of range. |
| FLOOR_PLAN_GAP | 422 | derived | Not possible: floor plan gap. |
| FORBIDDEN | 403 | hand | You do not have the right to do this. |
| GATE_DISABLED | 409 | derived | Not possible: gate disabled. |
| GRANT_ESCALATION | 403 | derived | Not possible: grant escalation. |
| HAS_LIVE_BOOKING | 409 | derived | Not possible: has live booking. |
| HAS_PAYMENTS | 409 | derived | Not possible: has payments. |
| HOLD_EXPIRY_PAST | 422 | derived | Not possible: hold expiry past. |
| HOLD_EXPIRY_REQUIRED | 422 | derived | Hold expiry is required. |
| HOME_COMPANY | 400 | hand | This works only in your own company. |
| IDEMPOTENCY_IN_PROGRESS | 409 | hand | Still working on your last tap. Checking… |
| IDEMPOTENCY_KEY_REQUIRED | 428 | hand | The app could not send this safely. Update the app. |
| IDEMPOTENCY_KEY_REUSED | 422 | hand | This was already sent with different details. Start again. |
| IDEMPOTENCY_MISMATCH | 422 | hand | This was already sent with different details. Start again. |
| IDEMPOTENT_SECRET_REPLAY | 409 | hand | This was already done. |
| IMAGE_TOO_LARGE | 422 | derived | Not possible: image too large. |
| IMMUTABLE | 409 | derived | Not possible: immutable. |
| INSUFFICIENT_CASH | 409 | hand | Not enough cash for this. |
| INTERNAL_ERROR | 500 | hand | Something went wrong on the server. Try again. |
| INVALID_AMENITY | 400 | derived | The amenity is not valid. |
| INVALID_AREA_TYPE | 400 | derived | The area type is not valid. |
| INVALID_AUDIENCE | 401 | derived | The audience is not valid. |
| INVALID_BANK_ACCOUNT | 400 | derived | The bank account is not valid. |
| INVALID_BLOCK_TYPE | 400 | derived | The block type is not valid. |
| INVALID_CHARGE_TYPE | 400 | derived | The charge type is not valid. |
| INVALID_CO_APPLICANT | 400 | derived | The co applicant is not valid. |
| INVALID_CREDENTIALS | 400,401 | hand | Wrong company code, phone or PIN. |
| INVALID_FLAT_TYPE | 400 | derived | The flat type is not valid. |
| INVALID_FLOOR_PLAN | 400 | derived | The floor plan is not valid. |
| INVALID_MILESTONE_TEMPLATE | 400 | derived | The milestone template is not valid. |
| INVALID_PERMISSION | 400 | derived | The permission is not valid. |
| INVALID_PLC_TYPE | 400 | derived | The PLC type is not valid. |
| INVALID_POSITIONS | 422 | derived | The positions is not valid. |
| INVALID_REFRESH_TOKEN | 401 | derived | The refresh token is not valid. |
| INVALID_ROLE | 400 | derived | The role is not valid. |
| INVALID_ROOM_TYPE | 400 | derived | The room type is not valid. |
| INVALID_SCOPE | 400 | derived | The scope is not valid. |
| INVALID_SPEC_ITEM | 400 | derived | The spec item is not valid. |
| INVALID_STATE | 409 | derived | The state is not valid. |
| INVALID_TEAM | 400 | derived | The team is not valid. |
| INVALID_TOKEN | 401 | hand | Your session ended. Open the app again. |
| IN_USE | 409 | derived | Not possible: in use. |
| KYC_CONFLICT | 409 | derived | Not possible: KYC conflict. |
| LAST_SUPER_ADMIN | 409 | derived | Not possible: last super admin. |
| LEAD_CONVERTED | 409 | derived | Not possible: lead converted. |
| LEGACY_GONE | 410 | derived | Not possible: legacy gone. |
| LINEAGE_CONFLICT | 409 | derived | Not possible: lineage conflict. |
| LINK_CHANGED | 409 | hand | This phone's link changed. Link it again. |
| LINK_EXPIRED | 409,410 | hand | The link request expired. Start again. |
| LINK_INVALID | 401 | hand | This link is not valid. |
| LINK_PENDING | 401 | hand | Waiting for the Owner to approve this phone. |
| LINK_REVOKED | 401,410 | hand | This phone is no longer linked. |
| LOCKED | 423,409 | hand | The company is locked. |
| MERGED | 409 | derived | Not possible: merged. |
| MERGE_DONE | 409 | derived | Not possible: merge done. |
| MERGE_IN_PROGRESS | 409 | derived | Not possible: merge in progress. |
| MERGE_STATE | 409 | derived | Not possible: merge state. |
| MERGE_TIEOUT | 409 | derived | Not possible: merge tieout. |
| MFA_ENABLED | 409 | derived | Not possible: MFA enabled. |
| MFA_INVALID | 400,401 | derived | Not possible: MFA invalid. |
| MISSING_STAGES | 422 | derived | Not possible: missing stages. |
| NOTHING_TO_RAISE | 409 | derived | Nothing to raise. |
| NOTHING_TO_UNDO | 409 | derived | Nothing to undo. |
| NOT_ACTIVE | 409 | derived | This is not active. |
| NOT_ALLOWED | 403,409 | hand | You do not have the right to do this. |
| NOT_AVAILABLE | 409 | derived | This is not available. |
| NOT_CLEARED | 409 | hand | This payment is not cleared yet. |
| NOT_CONFIGURED | 409 | derived | This is not configured. |
| NOT_DRAFT | 409 | derived | This is not draft. |
| NOT_FOUND | 404 | hand | Not found. It may have been removed. |
| NOT_PENDING | 409 | derived | This is not pending. |
| NOT_READY | 409 | hand | Not ready yet. Try again in a moment. |
| NOT_SIGNED | 409 | derived | This is not signed. |
| NOT_TEST_DATA | 409 | derived | This is not test data. |
| NOT_VOIDED | 409 | derived | This is not voided. |
| NO_BACKUP | 409 | derived | There is no backup. |
| NO_BROCHURE | 404 | derived | There is no brochure. |
| NO_CHANGE | 409 | hand | Nothing changed. |
| NO_CHANGES | 400 | hand | Nothing changed. |
| NO_COMPANY_CONTEXT | 403 | derived | There is no company context. |
| NO_DEFAULTS | 422 | derived | There is no defaults. |
| NO_DOC_NUMBER | 409 | derived | There is no document number. |
| NO_OVERDUE | 422 | derived | There is no overdue. |
| NO_OWNER | 400,409 | hand | This company has no Owner set. |
| NO_PHONE | 409 | derived | There is no phone. |
| NO_PIN | 409 | hand | No PIN is set for this login yet. |
| NO_ROLE | 400 | derived | There is no role. |
| NO_SUCH_COMPANY_CODE | 404 | derived | There is no such company code. |
| OPENING_EXISTS | 409 | derived | Not possible: opening exists. |
| OWNER_ONLY | 403 | hand | Only the Owner can do this. |
| OWNER_OR_SUPER_ADMIN_ONLY | 403 | hand | Only the Owner or a Super Admin can do this. |
| P5_MISSING | 422 | derived | P5 is missing. |
| PARKING_NOT_AVAILABLE | 409 | derived | Not possible: parking not available. |
| PART_HASH_MISMATCH | 422 | derived | Not possible: part hash mismatch. |
| PASSWORD_CHANGE_REQUIRED | 403 | derived | Password change is required. |
| PASSWORD_REUSED | 422 | derived | Not possible: password reused. |
| PAYLOAD_TOO_LARGE | 413 | hand | This is too large to send. |
| PENDING_PAYMENTS | 409 | derived | Not possible: pending payments. |
| PENDING_WOULD_EXCEED_CAP | 200 | derived | Not possible: pending would exceed cap. |
| PERMISSION_DENIED | 403 | hand | You do not have the right to do this. |
| PHONE_HAS_LOGIN | 409 | derived | Not possible: phone has login. |
| PHOTO_SOURCE_MISSING | 404 | derived | Photo source is missing. |
| PHRASE_MISMATCH | 400 | derived | Not possible: phrase mismatch. |
| PIN_LIMIT | 409 | hand | Too many PIN tries. Wait a little and try again. |
| PIN_LOCKED | 423 | hand | Too many wrong PINs. The PIN is locked for now. |
| PIN_MISMATCH | 422 | hand | The PINs do not match. |
| PIN_REQUIRED | 401 | hand | Enter your PIN to confirm. |
| PIN_REUSED | 422 | derived | Not possible: PIN reused. |
| PLAN_LOCKED | 409 | derived | Not possible: plan locked. |
| PLAN_NOT_APPLICABLE | 409 | hand | This plan does not apply here. |
| PLAN_ONE_TOWER | 409 | derived | Not possible: plan one tower. |
| PLAN_STAGES_MISSING | 409 | derived | Plan stages is missing. |
| PLATFORM_ONLY | 403 | derived | Not possible: platform only. |
| PLATFORM_OWNER_ONLY | 403 | derived | Not possible: platform owner only. |
| PRICE_CHANGED | 409 | hand | The price changed. Check it and confirm again. |
| PRICE_REQUIRED | 422 | derived | Price is required. |
| QUERY_TIMEOUT | 503 | hand | The server took too long. Try again. |
| RATE_LIMITED | 429 | hand | Too many requests. Wait a moment and try again. |
| REFRESH_TOKEN_EXPIRED | 401 | derived | Not possible: refresh token expired. |
| REFRESH_TOKEN_REUSED | 401 | derived | Not possible: refresh token reused. |
| REFUND_NOT_PENDING | 409 | derived | Not possible: refund not pending. |
| REPORT_NOT_FOUND | 404 | hand | This report is not available. |
| REQUEST_PENDING | 409 | derived | Not possible: request pending. |
| REQUEST_TIMEOUT | 504 | hand | The server took too long. Try again. |
| RESEED_RUNNING | 409 | derived | Not possible: reseed running. |
| RULE_PROPORTIONAL | 409 | derived | Not possible: rule proportional. |
| SALEABLE_REQUIRED | 422 | derived | Saleable is required. |
| SAME_FLAT | 400 | derived | Not possible: same flat. |
| SCOPE_ESCALATION | 403 | derived | Not possible: scope escalation. |
| SELF_ACCESS_CHANGE | 409 | derived | Not possible: self access change. |
| SELF_APPROVAL | 403 | derived | Not possible: self approval. |
| SELF_DEACTIVATE | 409 | derived | Not possible: self deactivate. |
| SELF_ESCALATION | 403 | derived | Not possible: self escalation. |
| SENSITIVE_DOCUMENT | 409 | derived | Not possible: sensitive document. |
| SEQUENCE_LOCKED | 409 | derived | Not possible: sequence locked. |
| SESSION_ENDED | 401 | hand | Your session ended. Open the app again. |
| SETUP_IN_PROGRESS | 401,403 | derived | Not possible: setup in progress. |
| SHED | 503 | hand | The server is busy. Try again in a moment. |
| SIGNUP_IP_LIMIT | 429 | derived | Not possible: signup IP limit. |
| SIGN_IN_REFUSED | 403 | derived | Not possible: sign in refused. |
| SITE_REPORTS_BUSY | 429 | derived | Not possible: site reports busy. |
| SITE_REPORTS_CLOSED | 424 | derived | Not possible: site reports closed. |
| SITE_REPORTS_DOWN | 424 | derived | Not possible: site reports down. |
| SITE_REPORTS_KEY_REFUSED | 424 | derived | Not possible: site reports key refused. |
| SITE_REPORTS_NOT_CONNECTED | 424 | derived | Not possible: site reports not connected. |
| SITE_REPORTS_NO_ACCESS | 403 | derived | Not possible: site reports no access. |
| SITE_REPORTS_NO_REPORT | 424 | derived | Not possible: site reports no report. |
| SITE_REPORTS_NO_SITE | 424 | derived | Not possible: site reports no site. |
| SITE_REPORTS_SETUP | 424 | derived | Not possible: site reports setup. |
| SLOT_FULL | 409 | derived | Not possible: slot full. |
| SLOT_TAKEN | 409 | derived | Not possible: slot taken. |
| SLOT_UNAVAILABLE | 409 | derived | Not possible: slot unavailable. |
| SLOW_DOWN | 429 | hand | Busy. Trying again shortly. |
| SPLIT_MISMATCH | 422 | derived | Not possible: split mismatch. |
| STAGE_COMPLETED | 409 | derived | Not possible: stage completed. |
| STAGE_COMPLETED_LOCKED | 409 | derived | Not possible: stage completed locked. |
| STAGE_IN_USE | 409 | derived | Not possible: stage in use. |
| STAGE_LOCKED | 409 | derived | Not possible: stage locked. |
| STAGE_NOT_FOUND | 404 | derived | Not possible: stage not found. |
| STAGE_NOT_IN_PLAN | 422 | derived | Not possible: stage not in plan. |
| STAGE_PLAN_EXISTS | 409 | derived | Not possible: stage plan exists. |
| STAGE_PLAN_REQUIRED | 422 | derived | Stage plan is required. |
| STALE_PHOTOS | 422 | derived | Not possible: stale photos. |
| STATE_FINAL | 409 | derived | Not possible: state final. |
| STATUS_LOCKED | 409 | derived | Not possible: status locked. |
| STATUS_NOT_MANUAL | 409 | derived | Not possible: status not manual. |
| STORAGE_ERROR | 502 | derived | Not possible: storage error. |
| STORAGE_REJECTED | 413,422 | derived | Not possible: storage rejected. |
| STORAGE_UNAVAILABLE | 503 | hand | File storage is not available. Try again later. |
| STORAGE_WRONG_FOLDER | 403 | derived | Not possible: storage wrong folder. |
| SUPABASE_NOT_CONFIGURED | 409 | derived | Not possible: supabase not configured. |
| SUPABASE_SMOKE_PENDING | 409 | derived | Not possible: supabase smoke pending. |
| SUPER_ADMIN_ONLY | 403 | hand | Only a Super Admin can do this. |
| SUPER_ADMIN_UNRESTRICTABLE | 409 | derived | Not possible: super admin unrestrictable. |
| SYSTEM_ROLE | 409 | derived | Not possible: system role. |
| TEST_SINK_REFUSED | 400 | derived | Not possible: test sink refused. |
| TOKEN_EXPIRED | 401 | hand | Your session ended. Open the app again. |
| TOKEN_REUSE | 401 | derived | Not possible: token reuse. |
| TOO_LARGE | 413 | hand | This is too large. |
| TOO_MANY_LINKED | 409 | hand | Too many phones are linked. Unlink one first. |
| TOO_MANY_PENDING | 409 | hand | Too many phones are waiting for approval. |
| TOO_MANY_ROWS | 422 | derived | Not possible: too many rows. |
| TOWER_NOT_IN_PROJECT | 404 | derived | Not possible: tower not in project. |
| UNAUTHENTICATED | 401 | hand | Your session ended. Open the app again. |
| UNDO_BLOCKED_BY_PAYMENTS | 409 | derived | Not possible: undo blocked by payments. |
| UNDO_EXPIRED | 410 | hand | It is too late to undo this. |
| UNKNOWN_PARAM | 400 | hand | Something in the request is not valid. |
| UNSUPPORTED_MEDIA | 422 | derived | Not possible: unsupported media. |
| UPLOAD_INCOMPLETE | 409 | derived | Not possible: upload incomplete. |
| USER_INACTIVE | 401 | hand | This login is not active. |
| USE_CONVERT | 409 | derived | Not possible: use convert. |
| VALIDATION_ERROR | 422 | hand | Some details are missing or not valid. |
| VERSION_CONFLICT | 409 | hand | Someone else changed this. Reload and try again. |
| VISITS_DISABLED | 409 | derived | Not possible: visits disabled. |
| WAIVER_OVER_OPEN | 409 | derived | Not possible: waiver over open. |
| WAIVER_STATE | 409 | derived | Not possible: waiver state. |
| WEAK_PIN | 422 | hand | That PIN is too easy to guess. Choose another. |
| WRONG_PASSWORD | 403 | derived | Not possible: wrong password. |
| OWNER_APP_COLD_LINE | — | hand | The app line is busy. Try again in a moment. |
| OWNER_APP_LINE | — | hand | The app line is busy. Try again in a moment. |
| OWNER_APP_MAX_ACTIVE | — | hand | Too many app requests at once. Try again in a moment. |
| OWNER_APP_MAX_COLD | — | hand | Too many app requests at once. Try again in a moment. |
| OWNER_APP_MAX_WRITES | — | hand | Too many changes at once. Try again in a moment. |
