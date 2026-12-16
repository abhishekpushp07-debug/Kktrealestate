
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4995 | 2 | 1.8 | 809.5 | 511 | 433 | 839 /health; 198 /auth/login-options |
| Home (after sign-in) | 7636 | 7 | 59.0 | 501.1 | 11642 | 3398 | 3808 /home/bundle?period=month; 3101 /auth/login; 2793 /catalogues |
| Bookings · first | 1968 | 2 | 9.8 | 108.3 | 731 | 368 | 466 /projects?page_size=100&with_total=false; 461 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7853 | 1 | 0.8 | 1204.1 | 709 | 709 | 957 /bookings/401/bundle |
| Customers · first | 5773 | 4 | 10.0 | 26.3 | 11935 | 5018 | 5347 /customers?page_size=24&sort=-created_at&card_segment=attent; 3468 /customers/segments; 2987 /customers?page_size=1&with_total=true |
| Masters · first | 214 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4220 | 2 | 3.1 | 52.0 | 1359 | 974 | 1156 /notifications/unread-count; 590 /auth/me |
| A v3 report (collections) · first | 787 | 1 | 0.3 | 79.7 | 0 | 0 | 156 /reports/v3/collections?page_size=500 |
| Universal · first | 4656 | 4 | 120.1 | 82.2 | 5850 | 2248 | 3019 /reports/v3/collections?page_size=500; 2274 /universal/meta; 1594 /catalogues |
| Home (again) · first | 9532 | 3 | 2.0 | 0.0 | 3418 | 2103 | 2366 /bookings/agreement-desk/list?counts_only=true; 1781 /auth/me; 252 /notifications/unread-count |
| Bookings · repeat | 1845 | 2 | 9.8 | 0.0 | 2519 | 1267 | 1425 /projects?page_size=100&with_total=false; 1390 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 423 | 1 | 0.8 | 0.0 | 156 | 156 | 322 /bookings/401/bundle |
| Customers · repeat | 4928 | 4 | 9.3 | 0.0 | 9971 | 4370 | 4817 /customers?page_size=24&sort=-created_at&card_segment=attent; 3596 /customers/segments; 2768 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 5596 | 3 | 4.3 | 0.0 | 5380 | 4575 | 4657 /universal/hub-figures; 677 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 253 /reports/data-quality |
| A v3 report (collections) · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 115 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 6082 | 7 | 169.4 | 0.0 | 1700 | 602 | 4190 /reports/v3/collections?page_size=500; 4109 /reports/presets?report_key=collections; 769 /home/bundle?period=month |
