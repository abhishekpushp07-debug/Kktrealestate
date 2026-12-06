
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4861 | 2 | 1.4 | 809.5 | 393 | 393 | 614 /health; 181 /auth/login-options |
| Home (after sign-in) | 6088 | 7 | 59.0 | 500.9 | 8702 | 2285 | 2700 /bootstrap; 2577 /catalogues; 1985 /home/bundle?period=month |
| Bookings · first | 3522 | 2 | 9.8 | 108.3 | 3746 | 1874 | 2169 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2164 /projects?page_size=100&with_total=false |
| A booking · first | 6960 | 1 | 0.8 | 1204.1 | 16 | 16 | 165 /bookings/401/bundle |
| Customers · first | 5705 | 4 | 10.0 | 26.3 | 9933 | 5109 | 5251 /customers?page_size=24&sort=-created_at&card_segment=attent; 2953 /customers/segments; 2076 /customers?page_size=1&with_total=true |
| Masters · first | 266 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4998 | 2 | 3.2 | 52.0 | 2627 | 1837 | 2187 /auth/me; 876 /notifications/unread-count |
| A v3 report (collections) · first | 2729 | 1 | 115.8 | 79.7 | 987 | 987 | 2036 /reports/v3/collections?page_size=500 |
| Universal · first | 22125 | 7 | 295.0 | 82.2 | 11052 | 5129 | 7228 /universal/run; 6142 /reports/presets?report_key=collections; 3523 /catalogues |
| Home (again) · first | 3097 | 2 | 29.6 | 0.0 | 4111 | 2272 | 2695 /home/bundle?period=month; 2107 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 484 | 2 | 0.7 | 0.0 | 0 | 0 | 172 /projects?page_size=100&with_total=false; 170 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2042 | 3 | 10.6 | 0.0 | 2686 | 1270 | 1507 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1481 /projects?page_size=100&with_total=false; 393 /bookings/401/bundle |
| Customers · repeat | 6279 | 4 | 9.3 | 0.0 | 11298 | 6047 | 6162 /customers?page_size=24&sort=-created_at&card_segment=attent; 2596 /customers/segments; 2364 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4975 | 5 | 8.9 | 0.0 | 6793 | 4094 | 4194 /reports/v3; 2118 /universal/hub-figures; 469 /reports/activity?from_date=2026-04-01&to_date=2026-11-27 |
| A v3 report (collections) · repeat | 109 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 87 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 5945 | 6 | 168.6 | 0.0 | 921 | 316 | 4470 /reports/v3/collections?page_size=500; 4406 /reports/presets?report_key=collections; 516 /catalogues |
