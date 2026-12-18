
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4793 | 2 | 1.8 | 809.5 | 426 | 322 | 1011 /health; 200 /auth/login-options |
| Home (after sign-in) | 9645 | 7 | 59.6 | 501.0 | 15934 | 6416 | 6682 /home/bundle?period=month; 3165 /catalogues; 2301 /auth/login |
| Bookings · first | 3408 | 2 | 9.9 | 108.3 | 3322 | 1662 | 1898 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1894 /projects?page_size=100&with_total=false |
| A booking · first | 7901 | 1 | 0.8 | 1204.1 | 757 | 757 | 1124 /bookings/401/bundle |
| Customers · first | 6880 | 5 | 12.6 | 26.3 | 14194 | 6309 | 6475 /customers?page_size=24&sort=-created_at&card_segment=attent; 3896 /customers/segments; 3077 /customers?page_size=1&with_total=true |
| Masters · first | 1600 | 1 | 0.7 | 5.5 | 518 | 518 | 1089 /notifications/unread-count |
| Reports · first | 541 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 2351 | 1 | 115.8 | 79.7 | 1029 | 1029 | 1667 /reports/v3/collections?page_size=500 |
| Universal · first | 5830 | 1 | 0.7 | 0.0 | 782 | 782 | 5148 /reports/presets?report_key=collections |
| Home (again) · first | 11562 | 5 | 31.9 | 82.2 | 10498 | 6415 | 6849 /home/bundle?period=month; 2028 /bookings/agreement-desk/list?counts_only=true; 1221 /catalogues |
| Bookings · repeat | 2082 | 2 | 9.9 | 0.0 | 3154 | 1612 | 1736 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1643 /projects?page_size=100&with_total=false |
| A booking · repeat | 452 | 1 | 0.8 | 0.0 | 281 | 281 | 385 /bookings/401/bundle |
| Customers · repeat | 6072 | 4 | 9.4 | 0.0 | 10941 | 5445 | 5963 /customers?page_size=24&sort=-created_at&card_segment=attent; 3382 /customers/segments; 2588 /customers?page_size=1&with_total=true |
| Masters · repeat | 32 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 9092 | 1 | 0.6 | 0.0 | 2458 | 2458 | 2803 /auth/me |
| A v3 report (collections) · repeat | 7127 | 3 | 116.9 | 0.0 | 4125 | 2059 | 6854 /notifications/unread-count; 4243 /reports/v3/collections?page_size=500; 4151 /reports/presets?report_key=collections |
| Universal · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 11522 | 9 | 57.3 | 0.0 | 6586 | 4436 | 4759 /home/bundle?period=month; 1511 /universal/meta; 1069 /universal/views |
