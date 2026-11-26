
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6213 | 2 | 1.8 | 989.0 | 100 | 90 | 957 /auth/login-options; 197 /health |
| Home (after sign-in) | 9231 | 7 | 59.2 | 307.6 | 15568 | 6877 | 7194 /home/bundle?period=month; 3913 /catalogues; 1907 /bootstrap |
| Bookings · first | 2485 | 2 | 9.8 | 107.8 | 1295 | 648 | 1271 /projects?page_size=100&with_total=false; 851 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7268 | 1 | 0.8 | 1203.9 | 204 | 204 | 261 /bookings/401/bundle |
| Customers · first | 4093 | 4 | 10.1 | 25.8 | 7000 | 3337 | 3577 /customers?page_size=24&sort=-created_at&card_segment=attent; 2121 /customers/segments; 1522 /customers?page_size=1&with_total=true |
| Masters · first | 216 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 2786 | 2 | 3.2 | 51.3 | 1532 | 908 | 1266 /auth/me; 889 /notifications/unread-count |
| A v3 report (collections) · first | 3896 | 1 | 116.0 | 79.2 | 2333 | 2333 | 3193 /reports/v3/collections?page_size=500 |
| Universal · first | 7010 | 1 | 0.7 | 0.0 | 697 | 697 | 6038 /reports/presets?report_key=collections |
| Home (again) · first | 9586 | 5 | 31.7 | 0.0 | 9073 | 4419 | 4905 /home/bundle?period=month; 2255 /bookings/agreement-desk/list?counts_only=true; 1888 /catalogues |
| Bookings · repeat | 3338 | 2 | 6.8 | 0.0 | 4550 | 2416 | 2832 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2796 /projects?page_size=100&with_total=false |
| A booking · repeat | 425 | 1 | 0.8 | 0.0 | 279 | 279 | 326 /bookings/401/bundle |
| Customers · repeat | 6386 | 4 | 4.0 | 0.0 | 12978 | 6132 | 6211 /customers?page_size=24&sort=-created_at&card_segment=attent; 3306 /customers/segments; 2932 /customers?page_size=1&with_total=true |
| Masters · repeat | 31 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7595 | 3 | 4.4 | 0.0 | 11641 | 7168 | 7480 /universal/hub-figures; 2770 /reports/data-quality; 2249 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 729 | 1 | 0.6 | 0.0 | 511 | 511 | 633 /auth/me |
| Universal · repeat | 17115 | 2 | 116.7 | 0.0 | 1599 | 1542 | 4845 /reports/v3/collections?page_size=500; 4793 /reports/presets?report_key=collections |
| Home (again) · repeat | 9616 | 3 | 23.0 | 82.2 | 7010 | 4390 | 4996 /catalogues; 2588 /bookings/agreement-desk/list?counts_only=true; 493 /auth/me |
