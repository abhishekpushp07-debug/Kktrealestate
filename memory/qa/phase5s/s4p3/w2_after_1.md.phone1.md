
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7508 | 2 | 1.8 | 989.0 | 1519 | 1423 | 2416 /auth/login-options; 290 /health |
| Home (after sign-in) | 4585 | 7 | 59.4 | 181.5 | 4808 | 1678 | 1934 /auth/login; 1874 /home/bundle?period=month; 1032 /catalogues |
| Bookings · first | 3393 | 2 | 9.9 | 107.8 | 2917 | 2204 | 2484 /projects?page_size=100&with_total=false; 788 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7287 | 1 | 0.8 | 1203.9 | 61 | 61 | 178 /bookings/401/bundle |
| Customers · first | 3519 | 4 | 10.1 | 25.8 | 5705 | 2612 | 2937 /customers/segments; 2345 /customers?page_size=24&sort=-created_at&card_segment=attent; 580 /customers/rm-options |
| Masters · first | 266 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6913 | 2 | 3.2 | 51.3 | 439 | 254 | 323 /auth/me; 294 /notifications/unread-count |
| A v3 report (collections) · first | 3685 | 1 | 115.5 | 79.2 | 2007 | 2007 | 2960 /reports/v3/collections?page_size=500 |
| Universal · first | 15410 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 5382 | 5 | 31.6 | 82.2 | 3605 | 2402 | 2902 /home/bundle?period=month; 783 /notifications/unread-count; 610 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2387 | 2 | 6.9 | 0.0 | 1951 | 1333 | 1746 /projects?page_size=100&with_total=false; 896 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 297 | 1 | 0.8 | 0.0 | 78 | 78 | 169 /bookings/401/bundle |
| Customers · repeat | 3109 | 4 | 4.0 | 0.0 | 5234 | 2804 | 2840 /customers?page_size=24&sort=-created_at&card_segment=attent; 1630 /customers?page_size=1&with_total=true; 1408 /customers/segments |
| Masters · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3410 | 2 | 3.0 | 0.0 | 4290 | 2381 | 2808 /reports/activity?from_date=2026-04-01&to_date=2026-11-26; 2130 /reports/data-quality |
| A v3 report (collections) · repeat | 322 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 7778 | 6 | 273.5 | 0.0 | 8267 | 4893 | 6498 /universal/run; 1398 /catalogues; 1111 /auth/me |
| Home (again) · repeat | 6208 | 2 | 29.9 | 0.0 | 5482 | 4907 | 5079 /home/bundle?period=month; 663 /bookings/agreement-desk/list?counts_only=true |
