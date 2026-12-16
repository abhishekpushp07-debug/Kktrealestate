
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 8135 | 2 | 1.8 | 1306.8 | 635 | 425 | 1859 /auth/login-options; 394 /health |
| Home (after sign-in) | 10535 | 8 | 844.0 | 30.2 | 14076 | 3854 | 6395 /bookings/agreement-desk/list; 6059 /catalogues; 2555 /bootstrap |
| Bookings · first | 3952 | 2 | 199.0 | 105.0 | 2883 | 1464 | 2594 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1772 /projects?page_size=100&with_total=false |
| A booking · first | 7491 | 3 | 2.5 | 1198.0 | 597 | 208 | 694 /bookings/401/actions; 664 /bookings/401; 659 /bookings/401/ledger |
| Customers · first | 5294 | 5 | 57.5 | 25.8 | 7715 | 2974 | 3442 /customers?page_size=24&sort=-created_at&card_segment=attent; 2491 /customers?page_size=1&with_total=true; 2472 /customers/segments |
| Masters · first | 1011 | 1 | 0.7 | 5.5 | 408 | 408 | 420 /notifications/unread-count |
| Reports · first | 508 | 0 | 0.0 | 51.3 | 0 | 0 |  |
| A v3 report (collections) · first | 5045 | 1 | 567.6 | 79.2 | 1290 | 1290 | 4430 /reports/v3/collections?page_size=500 |
| Universal · first | 6592 | 1 | 0.7 | 0.0 | 1245 | 1245 | 5459 /reports/presets?report_key=collections |
| Home (again) · first | 10811 | 7 | 890.4 | 0.0 | 9745 | 3570 | 6585 /bookings/agreement-desk/list; 5793 /home/bundle?period=month; 1854 /reports/presets |
| Bookings · repeat | 1871 | 2 | 20.8 | 0.0 | 2271 | 1138 | 1464 /projects?page_size=100&with_total=false; 1379 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 518 | 3 | 2.5 | 0.0 | 705 | 240 | 414 /bookings/401/actions; 411 /bookings/401/ledger; 339 /bookings/401 |
| Customers · repeat | 6666 | 4 | 4.9 | 0.0 | 12526 | 6322 | 6550 /customers?page_size=24&sort=-created_at&card_segment=attent; 3080 /customers/segments; 3011 /customers?page_size=1&with_total=true |
| Masters · repeat | 42 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8707 | 3 | 4.8 | 0.0 | 4374 | 2582 | 3071 /reports/activity?from_date=2026-04-01&to_date=2026-11-24; 1453 /auth/me; 1175 /notifications/unread-count |
| A v3 report (collections) · repeat | 91 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6119 | 2 | 0.7 | 0.0 | 0 | 0 | 4352 /reports/v3/collections?page_size=500; 4310 /reports/presets?report_key=collections |
| Home (again) · repeat | 10853 | 7 | 1457.5 | 81.4 | 727 | 262 | 6854 /bookings/agreement-desk/list; 6268 /reports/v3/collections?page_size=500; 2380 /home/bundle?period=month |
