
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4785 | 2 | 1.8 | 809.5 | 206 | 192 | 387 /health; 387 /auth/login-options |
| Home (after sign-in) | 7974 | 7 | 59.0 | 501.0 | 16776 | 4084 | 4283 /home/bundle?period=month; 3308 /bootstrap; 3287 /catalogues |
| Bookings · first | 3656 | 2 | 9.8 | 108.3 | 3263 | 1638 | 1904 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1867 /projects?page_size=100&with_total=false |
| A booking · first | 7601 | 1 | 0.8 | 1204.1 | 81 | 81 | 390 /bookings/401/bundle |
| Customers · first | 5987 | 4 | 10.0 | 26.3 | 11058 | 3823 | 5484 /customers?page_size=24&sort=-created_at&card_segment=attent; 4580 /customers/segments; 3981 /customers?page_size=1&with_total=true |
| Masters · first | 229 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5978 | 5 | 5.6 | 52.0 | 8794 | 4905 | 5072 /universal/hub-figures; 3272 /reports/v3; 489 /notifications/unread-count |
| A v3 report (collections) · first | 2862 | 1 | 115.8 | 79.7 | 1511 | 1511 | 2171 /reports/v3/collections?page_size=500 |
| Universal · first | 6178 | 1 | 0.7 | 0.0 | 1719 | 1719 | 5079 /reports/presets?report_key=collections |
| Home (again) · first | 10426 | 5 | 31.3 | 0.0 | 9004 | 5048 | 5910 /home/bundle?period=month; 2322 /bookings/agreement-desk/list?counts_only=true; 1542 /catalogues |
| Bookings · repeat | 3316 | 2 | 6.8 | 0.0 | 4746 | 2388 | 2727 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2577 /projects?page_size=100&with_total=false |
| A booking · repeat | 786 | 1 | 0.8 | 0.0 | 471 | 471 | 691 /bookings/401/bundle |
| Customers · repeat | 5482 | 4 | 4.0 | 0.0 | 14804 | 5106 | 5388 /customers?page_size=24&sort=-created_at&card_segment=attent; 4694 /customers/segments; 4595 /customers?page_size=1&with_total=true |
| Masters · repeat | 68 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2196 | 3 | 4.4 | 0.0 | 2840 | 1931 | 1940 /universal/hub-figures; 621 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 323 /reports/data-quality |
| A v3 report (collections) · repeat | 42 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16507 | 8 | 389.7 | 82.2 | 1959 | 1561 | 7352 /auth/me; 3669 /reports/v3/collections?page_size=500; 3620 /reports/presets?report_key=collections |
| Home (again) · repeat | 799 | 2 | 29.5 | 0.0 | 455 | 231 | 406 /home/bundle?period=month; 291 /bookings/agreement-desk/list?counts_only=true |
