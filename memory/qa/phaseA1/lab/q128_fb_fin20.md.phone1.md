
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5452 | 2 | 1.8 | 810.8 | 884 | 452 | 997 /auth/login-options; 638 /health |
| Home (after sign-in) | 5687 | 7 | 59.2 | 45.7 | 8792 | 2098 | 2507 /auth/login; 2278 /catalogues; 2122 /home/bundle?period=month |
| Bookings · first | 2416 | 2 | 9.8 | 108.3 | 1624 | 874 | 988 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 983 /projects?page_size=100&with_total=false |
| A booking · first | 8157 | 1 | 0.8 | 1204.1 | 878 | 878 | 1241 /bookings/401/bundle |
| Customers · first | 5732 | 4 | 10.1 | 26.3 | 13376 | 5109 | 5252 /customers?page_size=24&sort=-created_at&card_segment=attent; 4630 /customers/segments; 3587 /customers?page_size=1&with_total=true |
| Masters · first | 303 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5412 | 2 | 3.2 | 52.0 | 1803 | 1019 | 1121 /notifications/unread-count; 913 /auth/me |
| A v3 report (collections) · first | 3597 | 1 | 115.7 | 79.7 | 2153 | 2153 | 2919 /reports/v3/collections?page_size=500 |
| Universal · first | 6685 | 1 | 0.7 | 0.0 | 590 | 590 | 5659 /reports/presets?report_key=collections |
| Home (again) · first | 5193 | 3 | 1.0 | 0.0 | 0 | 0 | 699 /home/bundle?period=month; 633 /bookings/agreement-desk/list?counts_only=true; 623 /catalogues |
| Bookings · repeat | 6913 | 7 | 62.5 | 0.0 | 11271 | 6049 | 6472 /home/bundle?period=month; 1475 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1385 /projects?page_size=100&with_total=false |
| A booking · repeat | 2014 | 1 | 0.8 | 0.0 | 1651 | 1651 | 1922 /bookings/401/bundle |
| Customers · repeat | 5435 | 4 | 4.0 | 0.0 | 11157 | 5020 | 5306 /customers?page_size=24&sort=-created_at&card_segment=attent; 3287 /customers/segments; 2982 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7375 | 3 | 4.4 | 0.0 | 6967 | 5925 | 6046 /universal/hub-figures; 705 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 606 /reports/data-quality |
| A v3 report (collections) · repeat | 39 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 42 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 6429 | 7 | 168.9 | 0.0 | 644 | 231 | 4483 /reports/v3/collections?page_size=500; 4452 /reports/presets?report_key=collections; 454 /home/bundle?period=month |
