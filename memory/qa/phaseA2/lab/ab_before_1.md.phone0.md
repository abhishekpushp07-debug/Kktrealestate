
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4770 | 2 | 1.8 | 809.3 | 310 | 285 | 977 /health; 201 /auth/login-options |
| Home (after sign-in) | 7528 | 7 | 59.4 | 500.7 | 10151 | 4185 | 4327 /catalogues; 1987 /auth/login; 1931 /bootstrap |
| Bookings · first | 2480 | 2 | 9.8 | 108.3 | 1537 | 985 | 1025 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 614 /projects?page_size=100&with_total=false |
| A booking · first | 7110 | 1 | 0.8 | 1204.1 | 125 | 125 | 325 /bookings/401/bundle |
| Customers · first | 5194 | 4 | 10.1 | 26.3 | 9374 | 4432 | 4709 /customers?page_size=24&sort=-created_at&card_segment=attent; 3407 /customers/segments; 1797 /customers?page_size=1&with_total=true |
| Masters · first | 218 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3716 | 2 | 3.2 | 52.0 | 1271 | 697 | 957 /auth/me; 706 /notifications/unread-count |
| A v3 report (collections) · first | 2139 | 1 | 115.9 | 79.7 | 880 | 880 | 1520 /reports/v3/collections?page_size=500 |
| Universal · first | 5614 | 1 | 0.7 | 0.0 | 552 | 552 | 4917 /reports/presets?report_key=collections |
| Home (again) · first | 3648 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 3006 | 5 | 37.1 | 0.0 | 6500 | 2041 | 2243 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1908 /projects?page_size=100&with_total=false; 1693 /home/bundle?period=month |
| A booking · repeat | 257 | 1 | 0.8 | 0.0 | 6 | 6 | 163 /bookings/401/bundle |
| Customers · repeat | 1213 | 5 | 9.9 | 0.0 | 1426 | 658 | 702 /customers?page_size=24&sort=-created_at&card_segment=attent; 363 /customers?page_size=1&with_total=true; 242 /customers/segments |
| Masters · repeat | 582 | 1 | 0.6 | 0.0 | 265 | 265 | 287 /notifications/unread-count |
| Reports · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4859 | 2 | 116.5 | 0.0 | 3454 | 2424 | 4524 /reports/v3/collections?page_size=500; 4479 /reports/presets?report_key=collections |
| Home (again) · repeat | 12207 | 4 | 23.7 | 0.0 | 4944 | 3262 | 3535 /catalogues; 1010 /bookings/agreement-desk/list?counts_only=true; 903 /notifications/unread-count |
