
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4816 | 2 | 1.8 | 809.3 | 398 | 367 | 1003 /health; 212 /auth/login-options |
| Home (after sign-in) | 6861 | 7 | 59.6 | 500.9 | 11011 | 3217 | 3383 /catalogues; 3057 /home/bundle?period=month; 2082 /auth/login |
| Bookings · first | 2073 | 2 | 9.9 | 108.3 | 912 | 458 | 961 /projects?page_size=100&with_total=false; 550 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7301 | 1 | 0.8 | 1204.1 | 173 | 173 | 358 /bookings/401/bundle |
| Customers · first | 6030 | 4 | 10.1 | 26.3 | 10938 | 5106 | 5622 /customers?page_size=24&sort=-created_at&card_segment=attent; 3972 /customers/segments; 2831 /customers?page_size=1&with_total=true |
| Masters · first | 216 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3619 | 2 | 3.2 | 52.0 | 1253 | 679 | 734 /notifications/unread-count; 616 /auth/me |
| A v3 report (collections) · first | 803 | 1 | 0.3 | 79.7 | 0 | 0 | 179 /reports/v3/collections?page_size=500 |
| Universal · first | 10281 | 5 | 387.0 | 82.2 | 11445 | 6203 | 7962 /universal/run; 2246 /reports/v3/collections?page_size=500; 1514 /universal/meta |
| Home (again) · first | 3755 | 2 | 29.8 | 0.0 | 3276 | 2319 | 3062 /home/bundle?period=month; 1390 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 4899 | 4 | 8.2 | 0.0 | 2763 | 1054 | 1896 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1795 /projects?page_size=100&with_total=false; 509 /auth/me |
| A booking · repeat | 874 | 1 | 0.8 | 0.0 | 331 | 331 | 762 /bookings/401/bundle |
| Customers · repeat | 8392 | 7 | 10.4 | 0.0 | 11004 | 5799 | 6002 /customers?page_size=24&sort=-created_at&card_segment=attent; 2811 /customers/segments; 1702 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 23834 | 11 | 412.7 | 0.0 | 17441 | 6277 | 7812 /universal/run; 7564 /notifications/unread-count; 7221 /reports/v3/collections?page_size=500 |
| Home (again) · repeat | 6370 | 3 | 30.6 | 0.0 | 6368 | 4918 | 5734 /home/bundle?period=month; 1363 /bookings/agreement-desk/list?counts_only=true; 489 /auth/me |
