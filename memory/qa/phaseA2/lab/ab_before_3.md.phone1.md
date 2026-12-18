
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4823 | 2 | 1.8 | 809.5 | 631 | 321 | 540 /auth/login-options; 534 /health |
| Home (after sign-in) | 6276 | 7 | 59.5 | 501.0 | 11342 | 2600 | 3118 /home/bundle?period=month; 2882 /catalogues; 2603 /bootstrap |
| Bookings · first | 2463 | 2 | 9.9 | 108.3 | 1836 | 924 | 1074 /projects?page_size=100&with_total=false; 1070 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7221 | 1 | 0.8 | 1204.1 | 46 | 46 | 430 /bookings/401/bundle |
| Customers · first | 5785 | 4 | 10.1 | 26.3 | 10790 | 5298 | 5380 /customers?page_size=24&sort=-created_at&card_segment=attent; 3298 /customers/segments; 1805 /customers?page_size=1&with_total=true |
| Masters · first | 274 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5250 | 2 | 3.1 | 52.0 | 872 | 630 | 822 /auth/me; 574 /notifications/unread-count |
| A v3 report (collections) · first | 2624 | 1 | 115.9 | 79.7 | 1374 | 1374 | 2003 /reports/v3/collections?page_size=500 |
| Universal · first | 5760 | 1 | 0.7 | 0.0 | 150 | 150 | 4916 /reports/presets?report_key=collections |
| Home (again) · first | 2581 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 575 | 3 | 1.0 | 0.0 | 0 | 0 | 261 /home/bundle?period=month; 214 /bookings/agreement-desk/list?counts_only=true; 207 /catalogues |
| A booking · repeat | 804 | 4 | 1.8 | 0.0 | 83 | 83 | 726 /bookings/401/bundle; 222 /bookings/agreement-desk/list?counts_only=true; 217 /catalogues |
| Customers · repeat | 5694 | 6 | 5.0 | 0.0 | 9168 | 3746 | 3966 /customers?page_size=24&sort=-created_at&card_segment=attent; 2474 /customers/segments; 1852 /customers?page_size=1&with_total=true |
| Masters · repeat | 983 | 1 | 0.7 | 0.0 | 260 | 260 | 412 /notifications/unread-count |
| Reports · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4054 | 2 | 116.4 | 0.0 | 1651 | 1536 | 3512 /reports/v3/collections?page_size=500; 3462 /reports/presets?report_key=collections |
| Home (again) · repeat | 16112 | 5 | 53.2 | 0.0 | 14443 | 6116 | 6321 /home/bundle?period=month; 4462 /catalogues; 1803 /bookings/agreement-desk/list?counts_only=true |
