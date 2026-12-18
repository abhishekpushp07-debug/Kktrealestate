# Isolation proof — FAIL

Companies: KKT, TS7101, TS7202
GET routes: 387 in OpenAPI, 62 excluded (reasons in JSON), coverage 100%; answers {'200': 1106, '404': 638, '401': 30, '422': 120, '403': 56}
Leaks (ids / numbers / names / phones / emails / amounts / file names): 72
Search / filter calls with the other company's name and ids: 612
Id write routes (update / delete / actions / files) with other companies' ids: 1470 of 1470 (100%); 2xx answers: 2; answers {'404': 1252, '422': 166, '400': 12, '200': 2, '409': 12, '403': 26}
Per-company digests changed by the write attack: {'KKT': {'flats': ['050fd11f-4826-468f-8bc2-b87941fa030a']}, 'TS7101': {}, 'TS7202': {}}
Report caches A→B→A: 40 routes; A changed 0; B saw A 1
Background jobs run per company: 15 (0 errors)
Ownership: 23009 references checked, 0 cross-company
Numbering per company: {'TS7101': {'bookings': {'first': 1, 'count': 13, 'gapless': True}, 'payments': {'first': 1, 'count': 10, 'gapless': True}}, 'TS7202': {'bookings': {'first': 1, 'count': 11, 'gapless': True}, 'payments': {'first': 1, 'count': 10, 'gapless': True}}}
Suspend B: {'suspend': 200, 'b_after': 401, 'a_after': 200, 'reactivate': 200, 'ok': True}
Own signed links open (no session), moved c= refused: {'KKT': {'file_own': 200, 'same_bytes': True, 'moved_to_other_file': 403, 'c_changed': 403}, 'TS7101': {'file_own': 200, 'same_bytes': True, 'moved_to_other_file': 403, 'c_changed': 403}, 'TS7202': {'file_own': 200, 'same_bytes': True, 'moved_to_other_file': 403, 'c_changed': 403}, 'ok': True}
Platform-only as A: {'/admin/backups': 403, '/admin/ops': 403, '/admin/scope': 403, '/platform/companies': 403}
5xx / errors: 0
Owner-app cache A→B→A (OA2): None
