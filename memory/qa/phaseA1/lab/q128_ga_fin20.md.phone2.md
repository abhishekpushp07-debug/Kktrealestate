
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5338 | 2 | 1.8 | 810.8 | 1041 | 542 | 883 /health; 840 /auth/login-options |
| Home (after sign-in) | 8604 | 7 | 59.0 | 45.7 | 13464 | 4202 | 5206 /home/bundle?period=month; 2727 /auth/login; 2591 /catalogues |
| Bookings · first | 2696 | 2 | 9.8 | 108.3 | 2290 | 1202 | 1294 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1253 /projects?page_size=100&with_total=false |
| A booking · first | 7051 | 1 | 0.3 | 1204.1 | 0 | 0 | 182 /bookings/401/bundle |
| Customers · first | 6190 | 5 | 10.8 | 26.3 | 15343 | 5502 | 5766 /customers?page_size=24&sort=-created_at&card_segment=attent; 4894 /customers/segments; 4181 /customers?page_size=1&with_total=true |
| Masters · first | 274 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4061 | 2 | 3.2 | 52.0 | 1735 | 1255 | 1673 /notifications/unread-count; 649 /auth/me |
| A v3 report (collections) · first | 3094 | 1 | 115.7 | 79.7 | 1406 | 1406 | 2379 /reports/v3/collections?page_size=500 |
| Universal · first | 6929 | 1 | 0.7 | 0.0 | 1029 | 1029 | 5780 /reports/presets?report_key=collections |
| Home (again) · first | 11484 | 4 | 2.6 | 82.2 | 4860 | 2113 | 2325 /bookings/agreement-desk/list?counts_only=true; 1967 /catalogues; 688 /auth/me |
| Bookings · repeat | 3481 | 2 | 9.8 | 0.0 | 5473 | 2905 | 3082 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2735 /projects?page_size=100&with_total=false |
| A booking · repeat | 904 | 1 | 0.8 | 0.0 | 416 | 416 | 799 /bookings/401/bundle |
| Customers · repeat | 5152 | 4 | 4.0 | 0.0 | 9281 | 4625 | 5011 /customers?page_size=24&sort=-created_at&card_segment=attent; 2922 /customers/segments; 2099 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8873 | 5 | 8.9 | 0.0 | 10175 | 6537 | 7018 /reports/v3; 3359 /universal/hub-figures; 579 /reports/activity?from_date=2026-04-01&to_date=2026-11-27 |
| A v3 report (collections) · repeat | 104 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 17383 | 7 | 409.6 | 0.0 | 835 | 709 | 3798 /reports/v3/collections?page_size=500; 3524 /reports/presets?report_key=collections; 2156 /universal/run |
| Home (again) · repeat | 632 | 2 | 29.3 | 0.0 | 91 | 81 | 318 /home/bundle?period=month; 160 /bookings/agreement-desk/list?counts_only=true |
