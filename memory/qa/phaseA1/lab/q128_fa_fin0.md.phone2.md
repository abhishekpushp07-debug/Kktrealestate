
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4880 | 2 | 1.8 | 809.5 | 205 | 104 | 294 /health; 205 /auth/login-options |
| Home (after sign-in) | 9758 | 7 | 59.0 | 500.8 | 14010 | 5285 | 6112 /home/bundle?period=month; 2981 /auth/login; 2665 /catalogues |
| Bookings · first | 2546 | 2 | 9.8 | 108.3 | 1228 | 615 | 1490 /projects?page_size=100&with_total=false; 1028 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7974 | 1 | 0.8 | 1204.1 | 721 | 721 | 1184 /bookings/401/bundle |
| Customers · first | 9001 | 6 | 13.2 | 26.3 | 10591 | 5442 | 5754 /customers?page_size=24&sort=-created_at&card_segment=attent; 3057 /customers/segments; 2260 /customers?page_size=1&with_total=true |
| Masters · first | 297 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 516 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 3001 | 1 | 115.6 | 79.7 | 1446 | 1446 | 2307 /reports/v3/collections?page_size=500 |
| Universal · first | 6496 | 1 | 0.3 | 0.0 | 0 | 0 | 6011 /reports/presets?report_key=collections |
| Home (again) · first | 6794 | 6 | 53.3 | 82.2 | 6791 | 2766 | 3082 /catalogues; 2184 /home/bundle?period=month; 1230 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 3405 | 2 | 9.8 | 0.0 | 4450 | 2754 | 2839 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2636 /projects?page_size=100&with_total=false |
| A booking · repeat | 1407 | 1 | 0.8 | 0.0 | 1090 | 1090 | 1317 /bookings/401/bundle |
| Customers · repeat | 4695 | 4 | 9.3 | 0.0 | 10079 | 4471 | 4588 /customers?page_size=24&sort=-created_at&card_segment=attent; 3314 /customers/segments; 1982 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3340 | 3 | 4.3 | 0.0 | 2993 | 2710 | 2757 /universal/hub-figures; 254 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 200 /reports/data-quality |
| A v3 report (collections) · repeat | 34 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4881 | 2 | 116.4 | 0.0 | 448 | 441 | 3909 /reports/v3/collections?page_size=500; 3848 /reports/presets?report_key=collections |
| Home (again) · repeat | 7033 | 5 | 31.6 | 0.0 | 487 | 246 | 516 /auth/me; 515 /notifications/unread-count; 407 /home/bundle?period=month |
