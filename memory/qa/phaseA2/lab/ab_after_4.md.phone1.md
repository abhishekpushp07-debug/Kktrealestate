
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5002 | 2 | 1.8 | 809.5 | 729 | 436 | 559 /health; 496 /auth/login-options |
| Home (after sign-in) | 8096 | 7 | 59.3 | 500.7 | 11166 | 3369 | 4368 /catalogues; 2850 /auth/login; 2533 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2796 | 2 | 9.8 | 108.3 | 2377 | 1203 | 1357 /projects?page_size=100&with_total=false; 1354 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7219 | 1 | 0.8 | 1204.1 | 347 | 347 | 470 /bookings/401/bundle |
| Customers · first | 4573 | 4 | 10.1 | 26.3 | 10178 | 4000 | 4157 /customers?page_size=24&sort=-created_at&card_segment=attent; 3496 /customers/segments; 2612 /customers?page_size=1&with_total=true |
| Masters · first | 269 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6012 | 3 | 4.5 | 52.0 | 6511 | 5319 | 5482 /universal/hub-figures; 959 /notifications/unread-count; 672 /auth/me |
| A v3 report (collections) · first | 3093 | 1 | 116.0 | 79.7 | 1675 | 1675 | 2386 /reports/v3/collections?page_size=500 |
| Universal · first | 10093 | 1 | 0.7 | 0.0 | 382 | 382 | 5288 /reports/presets?report_key=collections |
| Home (again) · first | 1264 | 3 | 1.0 | 82.2 | 0 | 0 | 263 /home/bundle?period=month; 206 /bookings/agreement-desk/list?counts_only=true; 167 /catalogues |
| Bookings · repeat | 4104 | 6 | 61.9 | 0.0 | 8931 | 2206 | 2556 /home/bundle?period=month; 2385 /catalogues; 1854 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2083 | 2 | 1.4 | 0.0 | 1164 | 734 | 998 /bookings/401/bundle; 498 /notifications/unread-count |
| Customers · repeat | 5850 | 4 | 9.3 | 0.0 | 13489 | 5397 | 5751 /customers?page_size=24&sort=-created_at&card_segment=attent; 4068 /customers/segments; 3766 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7390 | 2 | 3.1 | 0.0 | 9383 | 6838 | 7089 /reports/data-quality; 3073 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 83 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6024 | 2 | 0.7 | 0.0 | 0 | 0 | 4464 /reports/v3/collections?page_size=500; 4444 /reports/presets?report_key=collections |
| Home (again) · repeat | 6544 | 9 | 152.1 | 0.0 | 3241 | 1308 | 1990 /reports/v3/collections?page_size=500; 1624 /home/bundle?period=month; 1066 /bookings/agreement-desk/list?counts_only=true |
