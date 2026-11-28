
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4794 | 2 | 1.8 | 809.4 | 271 | 214 | 940 /health; 200 /auth/login-options |
| Home (after sign-in) | 7487 | 7 | 59.4 | 501.1 | 9948 | 4072 | 4205 /catalogues; 2114 /home/bundle?period=month; 2004 /auth/login |
| Bookings · first | 2488 | 2 | 9.8 | 108.3 | 1582 | 1001 | 1048 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 693 /projects?page_size=100&with_total=false |
| A booking · first | 7110 | 1 | 0.8 | 1204.1 | 117 | 117 | 324 /bookings/401/bundle |
| Customers · first | 5197 | 4 | 10.1 | 26.3 | 9384 | 4483 | 4771 /customers?page_size=24&sort=-created_at&card_segment=attent; 3371 /customers/segments; 1715 /customers?page_size=1&with_total=true |
| Masters · first | 219 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3715 | 2 | 3.2 | 52.0 | 1348 | 784 | 963 /auth/me; 649 /notifications/unread-count |
| A v3 report (collections) · first | 2139 | 1 | 115.9 | 79.7 | 878 | 878 | 1516 /reports/v3/collections?page_size=500 |
| Universal · first | 5830 | 1 | 0.3 | 0.0 | 0 | 0 | 5006 /reports/presets?report_key=collections |
| Home (again) · first | 5377 | 4 | 30.8 | 82.2 | 3098 | 1491 | 1691 /home/bundle?period=month; 1240 /bookings/agreement-desk/list?counts_only=true; 406 /catalogues |
| Bookings · repeat | 564 | 2 | 6.8 | 0.0 | 320 | 162 | 243 /projects?page_size=100&with_total=false; 169 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 449 | 1 | 0.8 | 0.0 | 291 | 291 | 379 /bookings/401/bundle |
| Customers · repeat | 2296 | 6 | 10.6 | 0.0 | 1098 | 741 | 811 /customers?page_size=24&sort=-created_at&card_segment=attent; 313 /notifications/unread-count; 191 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 91 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 22475 | 8 | 409.9 | 0.0 | 12476 | 5812 | 7428 /universal/run; 4097 /reports/v3/collections?page_size=500; 3994 /reports/presets?report_key=collections |
| Home (again) · repeat | 4213 | 2 | 29.8 | 0.0 | 4211 | 3738 | 3948 /home/bundle?period=month; 497 /bookings/agreement-desk/list?counts_only=true |
