# Isolation proof — PASS

Companies: KKT, TS7101, TS7202
GET routes: 428 in OpenAPI, 62 excluded (reasons in JSON), coverage 100%; answers {'200': 1252, '404': 1108, '401': 118, '422': 144, '403': 306}
Leaks (ids / numbers / names / phones / emails / amounts / file names): 0
Search / filter calls with the other company's name and ids: 904
Id write routes (update / delete / actions / files) with other companies' ids: 2184 of 2184 (100%); 2xx answers: 0; answers {'404': 1502, '422': 174, '400': 12, '409': 6, '403': 434, '401': 56}
Per-company digests changed by the write attack: {'KKT': {}, 'TS7101': {}, 'TS7202': {}}
Report caches A→B→A: 40 routes; A changed 0; B saw A 0
Background jobs run per company: 15 (0 errors)
Ownership: 24405 references checked, 0 cross-company
Numbering per company: {'TS7101': {'bookings': {'first': 1, 'count': 13, 'gapless': True}, 'payments': {'first': 1, 'count': 10, 'gapless': True}}, 'TS7202': {'bookings': {'first': 1, 'count': 15, 'gapless': True}, 'payments': {'first': 1, 'count': 16, 'gapless': True}}}
Suspend B: {'suspend': 200, 'b_after': 401, 'a_after': 200, 'reactivate': 200, 'ok': True}
Own signed links open (no session), moved c= refused: {'KKT': {'file_own': 200, 'same_bytes': True, 'moved_to_other_file': 403, 'c_changed': 403}, 'TS7101': {'file_own': 200, 'same_bytes': True, 'moved_to_other_file': 403, 'c_changed': 403}, 'TS7202': {'file_own': 200, 'same_bytes': True, 'moved_to_other_file': 403, 'c_changed': 403}, 'ok': True}
Platform-only as A: {'/admin/backups': 403, '/admin/ops': 403, '/admin/scope': 403, '/platform/companies': 403}
5xx / errors: 0
Owner-app cache A→B→A (OA2): None
