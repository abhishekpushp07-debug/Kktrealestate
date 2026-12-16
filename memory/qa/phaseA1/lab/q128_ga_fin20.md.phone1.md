
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5347 | 2 | 1.8 | 810.8 | 1061 | 635 | 915 /auth/login-options; 800 /health |
| Home (after sign-in) | 8795 | 7 | 59.0 | 45.7 | 12953 | 4199 | 5105 /home/bundle?period=month; 2990 /auth/login; 2397 /catalogues |
| Bookings · first | 2674 | 2 | 9.7 | 108.3 | 1973 | 987 | 1181 /projects?page_size=100&with_total=false; 1172 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7471 | 1 | 0.8 | 1204.1 | 287 | 287 | 530 /bookings/401/bundle |
| Customers · first | 5691 | 4 | 10.1 | 26.3 | 15063 | 5086 | 5236 /customers?page_size=24&sort=-created_at&card_segment=attent; 4452 /customers/segments; 4370 /customers?page_size=1&with_total=true |
| Masters · first | 274 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4057 | 2 | 3.2 | 52.0 | 1694 | 1254 | 1661 /notifications/unread-count; 1013 /auth/me |
| A v3 report (collections) · first | 3078 | 1 | 115.7 | 79.7 | 1440 | 1440 | 2457 /reports/v3/collections?page_size=500 |
| Universal · first | 7304 | 1 | 0.7 | 0.0 | 1013 | 1013 | 5990 /reports/presets?report_key=collections |
| Home (again) · first | 11144 | 4 | 2.6 | 0.0 | 4260 | 1909 | 2233 /bookings/agreement-desk/list?counts_only=true; 2000 /catalogues; 774 /auth/me |
| Bookings · repeat | 3451 | 2 | 9.8 | 0.0 | 4636 | 2520 | 3009 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2557 /projects?page_size=100&with_total=false |
| A booking · repeat | 800 | 1 | 0.8 | 0.0 | 385 | 385 | 694 /bookings/401/bundle |
| Customers · repeat | 5251 | 4 | 4.0 | 0.0 | 10333 | 4678 | 5170 /customers?page_size=24&sort=-created_at&card_segment=attent; 3212 /customers/segments; 2262 /customers?page_size=1&with_total=true |
| Masters · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8967 | 5 | 8.9 | 0.0 | 10069 | 6539 | 7014 /reports/v3; 3355 /universal/hub-figures; 590 /reports/activity?from_date=2026-04-01&to_date=2026-11-27 |
| A v3 report (collections) · repeat | 177 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 201 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 6235 | 6 | 168.3 | 0.0 | 741 | 252 | 4961 /reports/v3/collections?page_size=500; 4904 /reports/presets?report_key=collections; 449 /catalogues |
