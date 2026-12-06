
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7712 | 2 | 1.8 | 1261.6 | 430 | 347 | 1523 /auth/login-options; 592 /health |
| Home (after sign-in) | 10202 | 16 | 143.8 | 30.2 | 11284 | 3914 | 4155 /home/bundle?period=month; 2543 /bootstrap; 2213 /auth/login |
| Bookings · first | 2652 | 3 | 54.9 | 105.0 | 2528 | 1079 | 1255 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1134 /projects?page_size=100&with_total=false; 858 /catalogues |
| A booking · first | 8913 | 3 | 2.4 | 1198.0 | 5253 | 2033 | 2185 /bookings/401; 2126 /bookings/401/ledger; 2119 /bookings/401/actions |
| Customers · first | 3283 | 4 | 10.1 | 25.8 | 5688 | 2689 | 2795 /customers?page_size=24&sort=-created_at&card_segment=attent; 1417 /customers?page_size=1&with_total=true; 1259 /customers/segments |
| Masters · first | 1229 | 1 | 0.3 | 5.5 | 0 | 0 | 232 /auth/me |
| Reports · first | 710 | 3 | 1.0 | 51.3 | 0 | 0 | 176 /universal/hub-figures; 171 /reports/v3; 161 /auth/me |
| A v3 report (collections) · first | 10606 | 3 | 117.2 | 79.2 | 3472 | 1654 | 5357 /reports/presets?report_key=collections; 2383 /reports/v3/collections?page_size=500; 436 /notifications/unread-count |
| Universal · first | 14365 | 5 | 294.2 | 82.3 | 9655 | 6321 | 7872 /universal/run; 2853 /catalogues; 788 /universal/meta |
| Home (again) · first | 3695 | 6 | 136.2 | 0.0 | 11506 | 2888 | 3383 /home/bundle?period=month; 3300 /bookings/agreement-desk/list; 2303 /project-loans/reminders/home |
| Bookings · repeat | 1097 | 2 | 6.8 | 0.0 | 1120 | 576 | 678 /projects?page_size=100&with_total=false; 594 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 688 | 3 | 2.4 | 0.0 | 1483 | 501 | 587 /bookings/401/ledger; 584 /bookings/401/actions; 568 /bookings/401 |
| Customers · repeat | 6232 | 4 | 4.0 | 0.0 | 13926 | 5854 | 6123 /customers?page_size=24&sort=-created_at&card_segment=attent; 3707 /customers/segments; 3399 /customers?page_size=1&with_total=true |
| Masters · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4859 | 4 | 8.2 | 0.0 | 6952 | 4167 | 4189 /reports/v3; 2306 /universal/hub-figures; 523 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 15374 | 8 | 388.0 | 0.0 | 1050 | 913 | 7131 /auth/me; 3740 /reports/v3/collections?page_size=500; 3692 /reports/presets?report_key=collections |
| Home (again) · repeat | 1090 | 4 | 133.3 | 0.0 | 262 | 167 | 867 /bookings/agreement-desk/list; 452 /home/bundle?period=month; 159 /reports/presets |
