
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4760 | 2 | 1.8 | 809.3 | 322 | 295 | 943 /health; 196 /auth/login-options |
| Home (after sign-in) | 7575 | 7 | 59.2 | 500.9 | 10580 | 4165 | 4302 /catalogues; 2148 /home/bundle?period=month; 2074 /auth/login |
| Bookings · first | 2472 | 2 | 9.8 | 108.3 | 1544 | 985 | 1024 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 611 /projects?page_size=100&with_total=false |
| A booking · first | 7181 | 1 | 0.8 | 1204.1 | 125 | 125 | 321 /bookings/401/bundle |
| Customers · first | 5186 | 4 | 10.1 | 26.3 | 9239 | 4445 | 4762 /customers?page_size=24&sort=-created_at&card_segment=attent; 3371 /customers/segments; 1689 /customers?page_size=1&with_total=true |
| Masters · first | 221 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3719 | 2 | 3.2 | 52.0 | 1351 | 789 | 979 /auth/me; 749 /notifications/unread-count |
| A v3 report (collections) · first | 2131 | 1 | 115.9 | 79.7 | 837 | 837 | 1509 /reports/v3/collections?page_size=500 |
| Universal · first | 8686 | 1 | 0.7 | 0.0 | 554 | 554 | 5303 /reports/presets?report_key=collections |
| Home (again) · first | 4082 | 3 | 30.1 | 82.2 | 4139 | 1940 | 2292 /home/bundle?period=month; 1873 /bookings/agreement-desk/list?counts_only=true; 547 /catalogues |
| Bookings · repeat | 2658 | 3 | 7.4 | 0.0 | 1071 | 534 | 711 /projects?page_size=100&with_total=false; 656 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 178 /auth/me |
| A booking · repeat | 592 | 2 | 1.4 | 0.0 | 279 | 272 | 311 /notifications/unread-count; 180 /bookings/401/bundle |
| Customers · repeat | 5868 | 4 | 9.3 | 0.0 | 12630 | 5575 | 5735 /customers?page_size=24&sort=-created_at&card_segment=attent; 3740 /customers/segments; 2660 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 40 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5201 | 2 | 116.5 | 0.0 | 2055 | 1950 | 4411 /reports/v3/collections?page_size=500; 4343 /reports/presets?report_key=collections |
| Home (again) · repeat | 10405 | 5 | 52.6 | 0.0 | 6859 | 2843 | 3201 /home/bundle?period=month; 2643 /bookings/agreement-desk/list?counts_only=true; 1294 /catalogues |
