
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4903 | 2 | 1.8 | 809.5 | 1146 | 791 | 875 /health; 431 /auth/login-options |
| Home (after sign-in) | 6875 | 7 | 59.6 | 501.0 | 10928 | 3824 | 4066 /home/bundle?period=month; 3287 /catalogues; 1917 /auth/login |
| Bookings · first | 993 | 2 | 0.7 | 102.0 | 0 | 0 | 159 /projects?page_size=100&with_total=false; 157 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7415 | 3 | 10.7 | 1204.1 | 5607 | 2586 | 3214 /projects?page_size=100&with_total=false; 3185 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 592 /bookings/401/bundle |
| Customers · first | 6099 | 4 | 10.1 | 26.3 | 12446 | 5388 | 5662 /customers?page_size=24&sort=-created_at&card_segment=attent; 3683 /customers/segments; 3187 /customers?page_size=1&with_total=true |
| Masters · first | 227 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4872 | 2 | 3.2 | 52.0 | 2484 | 1614 | 1840 /auth/me; 1083 /notifications/unread-count |
| A v3 report (collections) · first | 4482 | 1 | 115.9 | 79.7 | 2281 | 2281 | 3798 /reports/v3/collections?page_size=500 |
| Universal · first | 5368 | 1 | 0.7 | 0.0 | 387 | 387 | 4682 /reports/presets?report_key=collections |
| Home (again) · first | 2093 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 6674 | 4 | 31.1 | 0.0 | 11138 | 5545 | 6094 /home/bundle?period=month; 3337 /bookings/agreement-desk/list?counts_only=true; 2837 /catalogues |
| A booking · repeat | 2517 | 2 | 1.5 | 0.0 | 3169 | 1585 | 2419 /bookings/401/bundle; 1829 /notifications/unread-count |
| Customers · repeat | 7444 | 4 | 4.0 | 0.0 | 16802 | 6981 | 7334 /customers?page_size=24&sort=-created_at&card_segment=attent; 4940 /customers/segments; 4607 /customers?page_size=1&with_total=true |
| Masters · repeat | 38 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 78 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4256 | 2 | 116.4 | 0.0 | 1732 | 1528 | 3870 /reports/v3/collections?page_size=500; 3850 /reports/presets?report_key=collections |
| Home (again) · repeat | 13115 | 4 | 23.7 | 0.0 | 7376 | 4750 | 5427 /catalogues; 1419 /bookings/agreement-desk/list?counts_only=true; 1059 /auth/me |
