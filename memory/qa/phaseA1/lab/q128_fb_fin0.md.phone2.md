
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4882 | 2 | 1.8 | 809.5 | 253 | 192 | 645 /health; 196 /auth/login-options |
| Home (after sign-in) | 6484 | 7 | 59.0 | 501.0 | 6421 | 1756 | 2838 /auth/login; 2402 /catalogues; 1815 /bootstrap |
| Bookings · first | 2197 | 2 | 9.8 | 108.3 | 1223 | 614 | 701 /projects?page_size=100&with_total=false; 697 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7064 | 1 | 0.8 | 1204.1 | 91 | 91 | 196 /bookings/401/bundle |
| Customers · first | 5781 | 4 | 10.0 | 26.3 | 9776 | 4984 | 5275 /customers?page_size=24&sort=-created_at&card_segment=attent; 3375 /customers?page_size=1&with_total=true; 1594 /customers/segments |
| Masters · first | 252 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6052 | 2 | 3.2 | 52.0 | 1379 | 1010 | 1263 /notifications/unread-count; 474 /auth/me |
| A v3 report (collections) · first | 4528 | 1 | 115.5 | 79.7 | 3064 | 3064 | 3816 /reports/v3/collections?page_size=500 |
| Universal · first | 9639 | 1 | 0.7 | 0.0 | 1026 | 1026 | 5330 /reports/presets?report_key=collections |
| Home (again) · first | 3831 | 3 | 30.0 | 82.2 | 4248 | 2602 | 2879 /home/bundle?period=month; 1213 /bookings/agreement-desk/list?counts_only=true; 631 /catalogues |
| Bookings · repeat | 3679 | 4 | 8.1 | 0.0 | 3305 | 1384 | 1690 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1552 /projects?page_size=100&with_total=false; 631 /auth/me |
| A booking · repeat | 1300 | 1 | 0.8 | 0.0 | 827 | 827 | 1219 /bookings/401/bundle |
| Customers · repeat | 5027 | 4 | 4.0 | 0.0 | 11712 | 4665 | 4907 /customers?page_size=24&sort=-created_at&card_segment=attent; 3802 /customers/segments; 2676 /customers?page_size=1&with_total=true |
| Masters · repeat | 77 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8758 | 3 | 4.3 | 0.0 | 8178 | 7542 | 7720 /universal/hub-figures; 588 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 300 /reports/data-quality |
| A v3 report (collections) · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 15665 | 8 | 389.6 | 0.0 | 583 | 490 | 3536 /reports/v3/collections?page_size=500; 3488 /reports/presets?report_key=collections; 1937 /universal/run |
| Home (again) · repeat | 640 | 2 | 29.3 | 0.0 | 100 | 89 | 318 /home/bundle?period=month; 159 /bookings/agreement-desk/list?counts_only=true |
