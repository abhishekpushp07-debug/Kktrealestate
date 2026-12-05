
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4824 | 2 | 1.8 | 809.4 | 530 | 470 | 596 /health; 519 /auth/login-options |
| Home (after sign-in) | 7031 | 7 | 59.6 | 500.8 | 12972 | 3313 | 3929 /catalogues; 3420 /home/bundle?period=month; 3185 /bootstrap |
| Bookings · first | 3821 | 2 | 9.9 | 108.3 | 4004 | 2396 | 2472 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2036 /projects?page_size=100&with_total=false |
| A booking · first | 7591 | 1 | 0.8 | 1204.1 | 499 | 499 | 712 /bookings/401/bundle |
| Customers · first | 5398 | 4 | 10.1 | 26.3 | 9021 | 4042 | 4967 /customers?page_size=24&sort=-created_at&card_segment=attent; 3155 /customers?page_size=1&with_total=true; 2771 /customers/segments |
| Masters · first | 2203 | 1 | 2.5 | 5.5 | 280 | 280 | 513 /auth/me |
| Reports · first | 597 | 1 | 0.7 | 52.0 | 470 | 470 | 577 /notifications/unread-count |
| A v3 report (collections) · first | 3492 | 1 | 116.0 | 79.7 | 1985 | 1985 | 2834 /reports/v3/collections?page_size=500 |
| Universal · first | 6365 | 1 | 0.7 | 0.0 | 64 | 64 | 5471 /reports/presets?report_key=collections |
| Home (again) · first | 10281 | 5 | 31.8 | 0.0 | 8038 | 5958 | 6552 /home/bundle?period=month; 1255 /bookings/agreement-desk/list?counts_only=true; 1195 /notifications/unread-count |
| Bookings · repeat | 1978 | 2 | 9.9 | 0.0 | 2885 | 1491 | 1623 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1543 /projects?page_size=100&with_total=false |
| A booking · repeat | 891 | 1 | 0.8 | 0.0 | 637 | 637 | 793 /bookings/401/bundle |
| Customers · repeat | 4602 | 4 | 9.3 | 0.0 | 8478 | 4311 | 4496 /customers?page_size=24&sort=-created_at&card_segment=attent; 1944 /customers?page_size=1&with_total=true; 1907 /customers/segments |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6025 | 2 | 3.0 | 0.0 | 6976 | 5395 | 5691 /reports/data-quality; 1615 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 14401 | 4 | 117.9 | 0.0 | 4270 | 1631 | 6524 /auth/me; 6502 /notifications/unread-count; 4180 /reports/v3/collections?page_size=500 |
| Universal · repeat | 3171 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 3369 | 3 | 51.5 | 82.2 | 1977 | 1258 | 1465 /home/bundle?period=month; 573 /bookings/agreement-desk/list?counts_only=true; 553 /catalogues |
