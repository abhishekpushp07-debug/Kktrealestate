
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6200 | 2 | 1.8 | 989.0 | 190 | 187 | 1020 /auth/login-options; 203 /health |
| Home (after sign-in) | 6714 | 7 | 59.6 | 307.7 | 12386 | 4281 | 4609 /home/bundle?period=month; 3346 /catalogues; 1970 /bootstrap |
| Bookings · first | 2872 | 2 | 9.9 | 107.8 | 2440 | 1245 | 1333 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1306 /projects?page_size=100&with_total=false |
| A booking · first | 7412 | 1 | 0.8 | 1203.9 | 368 | 368 | 435 /bookings/401/bundle |
| Customers · first | 3891 | 4 | 10.1 | 25.8 | 6526 | 2895 | 3387 /customers?page_size=24&sort=-created_at&card_segment=attent; 2136 /customers/segments; 1690 /customers?page_size=1&with_total=true |
| Masters · first | 223 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7794 | 3 | 4.5 | 51.3 | 7546 | 7048 | 7206 /universal/hub-figures; 651 /notifications/unread-count; 185 /auth/me |
| A v3 report (collections) · first | 3000 | 1 | 115.8 | 79.2 | 1316 | 1316 | 2292 /reports/v3/collections?page_size=500 |
| Universal · first | 10383 | 1 | 0.7 | 0.0 | 380 | 380 | 6146 /reports/presets?report_key=collections |
| Home (again) · first | 6287 | 4 | 31.1 | 82.2 | 5168 | 3189 | 3472 /home/bundle?period=month; 1320 /bookings/agreement-desk/list?counts_only=true; 867 /catalogues |
| Bookings · repeat | 2124 | 3 | 7.5 | 0.0 | 3254 | 1284 | 1486 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1449 /projects?page_size=100&with_total=false; 985 /notifications/unread-count |
| A booking · repeat | 1091 | 1 | 0.8 | 0.0 | 589 | 589 | 964 /bookings/401/bundle |
| Customers · repeat | 3527 | 4 | 9.4 | 0.0 | 5211 | 3208 | 3422 /customers?page_size=24&sort=-created_at&card_segment=attent; 982 /customers?page_size=1&with_total=true; 784 /customers/segments |
| Masters · repeat | 32 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2507 | 1 | 1.6 | 0.0 | 2002 | 2002 | 2195 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 46 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 55 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 7879 | 7 | 148.3 | 0.0 | 2766 | 896 | 5213 /reports/v3/collections?page_size=500; 5157 /reports/presets?report_key=collections; 1695 /home/bundle?period=month |
