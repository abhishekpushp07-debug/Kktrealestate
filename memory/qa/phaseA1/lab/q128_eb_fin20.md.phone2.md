
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4889 | 2 | 1.8 | 809.5 | 434 | 418 | 775 /health; 279 /auth/login-options |
| Home (after sign-in) | 7787 | 7 | 59.0 | 500.7 | 15537 | 3756 | 4186 /home/bundle?period=month; 3282 /bootstrap; 3070 /catalogues |
| Bookings · first | 3671 | 2 | 9.8 | 108.3 | 3866 | 1936 | 2111 /projects?page_size=100&with_total=false; 2107 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7497 | 1 | 0.8 | 1204.1 | 388 | 388 | 482 /bookings/401/bundle |
| Customers · first | 5928 | 4 | 10.1 | 26.3 | 12058 | 3985 | 5430 /customers?page_size=24&sort=-created_at&card_segment=attent; 4585 /customers/segments; 3985 /customers?page_size=1&with_total=true |
| Masters · first | 224 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5900 | 5 | 5.6 | 52.0 | 8723 | 4874 | 5066 /universal/hub-figures; 3299 /reports/v3; 410 /notifications/unread-count |
| A v3 report (collections) · first | 2817 | 1 | 115.8 | 79.7 | 1435 | 1435 | 2137 /reports/v3/collections?page_size=500 |
| Universal · first | 6111 | 1 | 0.7 | 0.0 | 1768 | 1768 | 5040 /reports/presets?report_key=collections |
| Home (again) · first | 10508 | 5 | 31.6 | 0.0 | 9511 | 5219 | 6093 /home/bundle?period=month; 2405 /bookings/agreement-desk/list?counts_only=true; 1635 /catalogues |
| Bookings · repeat | 2935 | 2 | 6.8 | 0.0 | 4369 | 2348 | 2406 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2374 /projects?page_size=100&with_total=false |
| A booking · repeat | 568 | 1 | 0.8 | 0.0 | 242 | 242 | 495 /bookings/401/bundle |
| Customers · repeat | 6093 | 4 | 4.0 | 0.0 | 16014 | 5944 | 5998 /customers?page_size=24&sort=-created_at&card_segment=attent; 5293 /customers/segments; 3903 /customers?page_size=1&with_total=true |
| Masters · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2201 | 3 | 4.4 | 0.0 | 2839 | 1930 | 1942 /universal/hub-figures; 621 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 324 /reports/data-quality |
| A v3 report (collections) · repeat | 24 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16505 | 8 | 389.7 | 82.2 | 1817 | 1471 | 7152 /auth/me; 3824 /reports/v3/collections?page_size=500; 3772 /reports/presets?report_key=collections |
| Home (again) · repeat | 832 | 2 | 29.3 | 0.0 | 446 | 313 | 397 /bookings/agreement-desk/list?counts_only=true; 361 /home/bundle?period=month |
