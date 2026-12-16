
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6401 | 2 | 1.8 | 989.0 | 456 | 381 | 1190 /auth/login-options; 801 /health |
| Home (after sign-in) | 10685 | 8 | 59.4 | 307.7 | 9310 | 2602 | 5023 /home/bundle?period=month; 2885 /catalogues; 2379 /home/bundle?period=month |
| Bookings · first | 2516 | 2 | 9.9 | 107.8 | 1221 | 708 | 941 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 702 /projects?page_size=100&with_total=false |
| A booking · first | 7289 | 1 | 0.8 | 1203.9 | 343 | 343 | 417 /bookings/401/bundle |
| Customers · first | 4368 | 4 | 10.1 | 25.8 | 7477 | 3425 | 3836 /customers?page_size=24&sort=-created_at&card_segment=attent; 2192 /customers/segments; 1375 /customers?page_size=1&with_total=true |
| Masters · first | 2793 | 2 | 3.2 | 5.5 | 709 | 534 | 610 /notifications/unread-count; 214 /auth/me |
| Reports · first | 590 | 0 | 0.0 | 51.3 | 0 | 0 |  |
| A v3 report (collections) · first | 3326 | 1 | 115.5 | 79.2 | 1891 | 1891 | 2608 /reports/v3/collections?page_size=500 |
| Universal · first | 7130 | 1 | 0.7 | 0.0 | 604 | 604 | 6028 /reports/presets?report_key=collections |
| Home (again) · first | 8671 | 8 | 32.9 | 82.2 | 4231 | 1275 | 1586 /home/bundle?period=month; 1086 /bookings/agreement-desk/list?counts_only=true; 978 /auth/me |
| Bookings · repeat | 1109 | 2 | 6.8 | 0.0 | 1078 | 542 | 631 /projects?page_size=100&with_total=false; 558 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2589 | 1 | 0.8 | 0.0 | 1927 | 1927 | 2489 /bookings/401/bundle |
| Customers · repeat | 3102 | 4 | 4.0 | 0.0 | 5866 | 2865 | 2991 /customers?page_size=24&sort=-created_at&card_segment=attent; 1792 /customers/segments; 964 /customers?page_size=1&with_total=true |
| Masters · repeat | 85 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7632 | 1 | 1.3 | 0.0 | 7396 | 7396 | 7568 /universal/hub-figures |
| A v3 report (collections) · repeat | 8300 | 3 | 116.8 | 0.0 | 3529 | 2279 | 7428 /auth/me; 4893 /reports/v3/collections?page_size=500; 4830 /reports/presets?report_key=collections |
| Universal · repeat | 9777 | 1 | 0.7 | 0.0 | 285 | 285 | 2576 /notifications/unread-count |
| Home (again) · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
