
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4838 | 2 | 1.8 | 809.5 | 451 | 396 | 593 /health; 234 /auth/login-options |
| Home (after sign-in) | 7637 | 7 | 59.2 | 501.0 | 12508 | 3494 | 3636 /catalogues; 3147 /home/bundle?period=month; 2867 /auth/login |
| Bookings · first | 2321 | 2 | 9.8 | 108.3 | 1231 | 710 | 812 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 793 /projects?page_size=100&with_total=false |
| A booking · first | 8088 | 1 | 0.8 | 1204.1 | 714 | 714 | 1173 /bookings/401/bundle |
| Customers · first | 6295 | 4 | 10.1 | 26.3 | 11776 | 5358 | 5808 /customers?page_size=24&sort=-created_at&card_segment=attent; 3526 /customers/segments; 2626 /customers?page_size=1&with_total=true |
| Masters · first | 284 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8589 | 3 | 4.5 | 52.0 | 8602 | 7914 | 8004 /universal/hub-figures; 509 /auth/me; 289 /notifications/unread-count |
| A v3 report (collections) · first | 5222 | 1 | 115.4 | 79.7 | 3548 | 3548 | 4511 /reports/v3/collections?page_size=500 |
| Universal · first | 7289 | 1 | 0.7 | 0.0 | 192 | 192 | 6023 /reports/presets?report_key=collections |
| Home (again) · first | 11230 | 5 | 52.6 | 82.2 | 15494 | 6695 | 7217 /home/bundle?period=month; 5480 /catalogues; 2402 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 1597 | 2 | 9.8 | 0.0 | 1905 | 980 | 1089 /projects?page_size=100&with_total=false; 1084 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 518 | 1 | 0.8 | 0.0 | 152 | 152 | 442 /bookings/401/bundle |
| Customers · repeat | 3796 | 4 | 9.3 | 0.0 | 8124 | 3517 | 3682 /customers?page_size=24&sort=-created_at&card_segment=attent; 2320 /customers/segments; 1978 /customers?page_size=1&with_total=true |
| Masters · repeat | 47 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3645 | 3 | 4.3 | 0.0 | 4236 | 3361 | 3586 /universal/hub-figures; 775 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 272 /reports/data-quality |
| A v3 report (collections) · repeat | 100 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 99 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 5722 | 6 | 147.3 | 0.0 | 759 | 328 | 4219 /reports/v3/collections?page_size=500; 4196 /reports/presets?report_key=collections; 376 /auth/me |
