
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6228 | 2 | 1.8 | 989.0 | 127 | 83 | 1051 /auth/login-options; 277 /health |
| Home (after sign-in) | 6513 | 7 | 59.4 | 307.7 | 11197 | 3555 | 3883 /home/bundle?period=month; 2116 /catalogues; 2011 /auth/login |
| Bookings · first | 2899 | 2 | 9.9 | 107.8 | 2436 | 1226 | 1316 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1277 /projects?page_size=100&with_total=false |
| A booking · first | 7304 | 1 | 0.8 | 1203.9 | 48 | 48 | 310 /bookings/401/bundle |
| Customers · first | 3881 | 4 | 10.1 | 25.8 | 7547 | 3266 | 3394 /customers?page_size=24&sort=-created_at&card_segment=attent; 2145 /customers/segments; 1838 /customers?page_size=1&with_total=true |
| Masters · first | 269 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7870 | 3 | 4.5 | 51.3 | 8032 | 7234 | 7307 /universal/hub-figures; 1108 /auth/me; 439 /notifications/unread-count |
| A v3 report (collections) · first | 2914 | 1 | 115.8 | 79.2 | 1563 | 1563 | 2232 /reports/v3/collections?page_size=500 |
| Universal · first | 10540 | 1 | 0.7 | 0.0 | 106 | 106 | 6201 /reports/presets?report_key=collections |
| Home (again) · first | 7216 | 4 | 31.1 | 82.2 | 6566 | 4015 | 4258 /home/bundle?period=month; 1509 /bookings/agreement-desk/list?counts_only=true; 1099 /catalogues |
| Bookings · repeat | 1994 | 3 | 7.5 | 0.0 | 3128 | 1348 | 1473 /projects?page_size=100&with_total=false; 1412 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 594 /notifications/unread-count |
| A booking · repeat | 756 | 1 | 0.8 | 0.0 | 554 | 554 | 685 /bookings/401/bundle |
| Customers · repeat | 3182 | 4 | 9.4 | 0.0 | 3904 | 2904 | 3080 /customers?page_size=24&sort=-created_at&card_segment=attent; 602 /customers?page_size=1&with_total=true; 388 /customers/segments |
| Masters · repeat | 36 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2487 | 1 | 1.6 | 0.0 | 1914 | 1914 | 2097 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 76 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 13887 | 8 | 388.5 | 0.0 | 5801 | 4302 | 5998 /universal/run; 5020 /reports/v3/collections?page_size=500; 4990 /reports/presets?report_key=collections |
| Home (again) · repeat | 5231 | 3 | 30.3 | 0.0 | 3555 | 2166 | 2596 /home/bundle?period=month; 1740 /bookings/agreement-desk/list?counts_only=true; 319 /home/bundle?period=month |
