
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4706 | 2 | 1.8 | 683.1 | 500 | 470 | 991 /health; 268 /auth/login-options |
| Home (after sign-in) | 7588 | 10 | 60.2 | 500.9 | 10005 | 3229 | 3672 /home/bundle?period=month; 2783 /auth/login; 1793 /catalogues |
| Bookings · first | 2653 | 2 | 9.8 | 108.3 | 2334 | 1176 | 1588 /projects?page_size=100&with_total=false; 1232 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7063 | 1 | 0.8 | 1204.1 | 81 | 81 | 202 /bookings/401/bundle |
| Customers · first | 6884 | 4 | 10.1 | 26.3 | 12446 | 6105 | 6471 /customers?page_size=24&sort=-created_at&card_segment=attent; 3666 /customers/segments; 3134 /customers?page_size=1&with_total=true |
| Masters · first | 214 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5922 | 3 | 4.4 | 52.0 | 5902 | 5299 | 5379 /universal/hub-figures; 1036 /notifications/unread-count; 201 /auth/me |
| A v3 report (collections) · first | 4512 | 1 | 115.9 | 79.7 | 2176 | 2176 | 3886 /reports/v3/collections?page_size=500 |
| Universal · first | 8512 | 1 | 0.7 | 0.0 | 272 | 272 | 4595 /reports/presets?report_key=collections |
| Home (again) · first | 5272 | 4 | 52.0 | 82.2 | 6634 | 2821 | 3288 /home/bundle?period=month; 2976 /catalogues; 1436 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2925 | 3 | 10.5 | 0.0 | 3487 | 1699 | 1832 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1703 /projects?page_size=100&with_total=false; 293 /notifications/unread-count |
| A booking · repeat | 748 | 1 | 0.8 | 0.0 | 629 | 629 | 668 /bookings/401/bundle |
| Customers · repeat | 4725 | 4 | 9.3 | 0.0 | 10028 | 4582 | 4633 /customers?page_size=24&sort=-created_at&card_segment=attent; 2600 /customers/segments; 1992 /customers?page_size=1&with_total=true |
| Masters · repeat | 71 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 1551 | 1 | 1.3 | 0.0 | 1396 | 1396 | 1487 /universal/hub-figures |
| A v3 report (collections) · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 20215 | 7 | 143.2 | 0.0 | 10890 | 5952 | 6593 /catalogues; 4692 /reports/v3/collections?page_size=500; 4605 /reports/presets?report_key=collections |
| Home (again) · repeat | 6605 | 2 | 29.8 | 0.0 | 7754 | 5617 | 6382 /home/bundle?period=month; 2750 /bookings/agreement-desk/list?counts_only=true |
