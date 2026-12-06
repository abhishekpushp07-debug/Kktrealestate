
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6991 | 2 | 1.8 | 989.0 | 800 | 693 | 1978 /auth/login-options; 405 /health |
| Home (after sign-in) | 9861 | 7 | 59.4 | 181.5 | 18562 | 6202 | 7405 /home/bundle?period=month; 4215 /catalogues; 3184 /bootstrap |
| Bookings · first | 2928 | 2 | 9.8 | 107.8 | 2120 | 1133 | 1497 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1330 /projects?page_size=100&with_total=false |
| A booking · first | 7800 | 1 | 0.8 | 1203.9 | 390 | 390 | 914 /bookings/401/bundle |
| Customers · first | 4560 | 4 | 10.1 | 25.8 | 10172 | 3548 | 3998 /customers?page_size=24&sort=-created_at&card_segment=attent; 3242 /customers/segments; 3072 /customers?page_size=1&with_total=true |
| Masters · first | 1605 | 1 | 2.5 | 5.5 | 506 | 506 | 899 /auth/me |
| Reports · first | 7625 | 3 | 2.8 | 51.3 | 11120 | 6820 | 7013 /universal/hub-figures; 3990 /reports/v3; 590 /notifications/unread-count |
| A v3 report (collections) · first | 876 | 1 | 0.3 | 79.2 | 0 | 0 | 209 /reports/v3/collections?page_size=500 |
| Universal · first | 7728 | 5 | 407.7 | 82.2 | 11044 | 4414 | 5827 /universal/run; 4786 /catalogues; 1878 /reports/v3/collections?page_size=500 |
| Home (again) · first | 6288 | 4 | 30.8 | 0.0 | 6609 | 4814 | 5057 /home/bundle?period=month; 1008 /bookings/agreement-desk/list?counts_only=true; 668 /auth/me |
| Bookings · repeat | 1312 | 2 | 9.8 | 0.0 | 1296 | 697 | 805 /projects?page_size=100&with_total=false; 801 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 797 | 1 | 0.8 | 0.0 | 514 | 514 | 674 /bookings/401/bundle |
| Customers · repeat | 6389 | 4 | 9.3 | 0.0 | 13043 | 5968 | 6233 /customers?page_size=24&sort=-created_at&card_segment=attent; 3922 /customers/segments; 3336 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 10100 | 3 | 3.7 | 0.0 | 7042 | 4329 | 4578 /reports/data-quality; 1682 /reports/activity?from_date=2026-04-01&to_date=2026-11-26; 1345 /auth/me |
| A v3 report (collections) · repeat | 1922 | 1 | 0.7 | 0.0 | 625 | 625 | 910 /notifications/unread-count |
| Universal · repeat | 124 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 12135 | 5 | 167.8 | 0.0 | 12503 | 4943 | 5814 /reports/v3/collections?page_size=500; 5786 /reports/presets?report_key=collections; 5208 /home/bundle?period=month |
