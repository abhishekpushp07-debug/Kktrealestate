
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 8102 | 2 | 1.8 | 1306.8 | 1338 | 1143 | 1496 /health; 1469 /auth/login-options |
| Home (after sign-in) | 9797 | 9 | 972.6 | 30.2 | 8316 | 5775 | 7185 /home/bundle?period=month; 4796 /bookings/agreement-desk/list; 1868 /auth/login |
| Bookings · first | 3710 | 2 | 199.0 | 105.0 | 1631 | 1232 | 2248 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 705 /projects?page_size=100&with_total=false |
| A booking · first | 7084 | 3 | 2.4 | 1198.0 | 67 | 46 | 206 /bookings/401/actions; 142 /bookings/401/ledger; 122 /bookings/401 |
| Customers · first | 3101 | 4 | 49.7 | 25.8 | 3486 | 2312 | 2568 /customers?page_size=24&sort=-created_at&card_segment=attent; 1092 /customers/segments; 177 /customers?page_size=1&with_total=true |
| Masters · first | 260 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6800 | 3 | 9.8 | 51.3 | 6580 | 6160 | 6178 /universal/hub-figures; 585 /notifications/unread-count; 295 /auth/me |
| A v3 report (collections) · first | 4114 | 1 | 567.6 | 79.2 | 489 | 489 | 3475 /reports/v3/collections?page_size=500 |
| Universal · first | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 11031 | 7 | 890.7 | 81.4 | 7428 | 2547 | 6617 /bookings/agreement-desk/list; 4014 /home/bundle?period=month; 1387 /catalogues |
| Bookings · repeat | 2204 | 2 | 20.8 | 0.0 | 2458 | 1289 | 1493 /projects?page_size=100&with_total=false; 1398 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 710 | 3 | 2.4 | 0.0 | 544 | 314 | 593 /bookings/401/ledger; 570 /bookings/401; 159 /bookings/401/actions |
| Customers · repeat | 3413 | 4 | 4.9 | 0.0 | 7687 | 3071 | 3276 /customers?page_size=24&sort=-created_at&card_segment=attent; 2672 /customers/segments; 2425 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 10104 | 5 | 8.9 | 0.0 | 7342 | 4075 | 4461 /universal/hub-figures; 1997 /reports/data-quality; 1070 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 104 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 179 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 13515 | 7 | 1457.5 | 0.0 | 2995 | 1116 | 6613 /reports/v3/collections?page_size=500; 6587 /reports/presets?report_key=collections; 5228 /bookings/agreement-desk/list |
