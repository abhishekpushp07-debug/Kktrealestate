# Isolation proof — FAIL

Companies: KKT, TS7101, TS7202
GET routes: 372 in OpenAPI, 62 excluded (reasons in JSON), coverage 100%; answers {'200': 1246, '404': 764, '401': 24, '422': 144, '403': 302}
Leaks (ids / numbers / names / phones / emails / amounts / file names): 0
Id write routes (update / delete / actions / files) with other companies' ids: 1920 of 1920 (100%); 2xx answers: 0; answers {'404': 928, '422': 560, '409': 6, '403': 426}
Per-company digests changed by the write attack: {'KKT': [], 'TS7101': [], 'TS7202': []}
Report caches A→B→A: 40 routes; A changed 1; B saw A 0
Background jobs run per company: 15 (0 errors)
Ownership: 22288 references checked, 0 cross-company
Numbering per company: {'TS7101': {'bookings': {'first': 1, 'count': 5, 'gapless': True}, 'payments': {'first': 1, 'count': 13, 'gapless': True}}, 'TS7202': {'bookings': {'first': 1, 'count': 5, 'gapless': True}, 'payments': {'first': 1, 'count': 10, 'gapless': True}}}
Suspend B: {'suspend': 200, 'b_after': 401, 'a_after': 200, 'reactivate': 200, 'ok': True}
Platform-only as A: {'/admin/backups': 403, '/admin/ops': 403, '/admin/scope': 403, '/platform/companies': 403}
5xx / errors: 0
