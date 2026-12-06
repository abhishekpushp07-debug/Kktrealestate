
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5089 | 2 | 1.8 | 809.4 | 1158 | 680 | 788 /health; 677 /auth/login-options |
| Home (after sign-in) | 9384 | 7 | 59.3 | 500.9 | 14444 | 4869 | 5704 /home/bundle?period=month; 3036 /auth/login; 2982 /catalogues |
| Bookings · first | 3049 | 2 | 9.8 | 108.3 | 2143 | 1317 | 1663 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1256 /projects?page_size=100&with_total=false |
| A booking · first | 7556 | 1 | 0.8 | 1204.1 | 500 | 500 | 672 /bookings/401/bundle |
| Customers · first | 5885 | 4 | 10.1 | 26.3 | 14841 | 5273 | 5462 /customers?page_size=24&sort=-created_at&card_segment=attent; 4616 /customers/segments; 4065 /customers?page_size=1&with_total=true |
| Masters · first | 2986 | 2 | 2.8 | 5.5 | 608 | 608 | 697 /auth/me; 159 /notifications/unread-count |
| Reports · first | 1416 | 1 | 0.7 | 52.0 | 764 | 764 | 890 /notifications/unread-count |
| A v3 report (collections) · first | 4410 | 1 | 115.7 | 79.7 | 2714 | 2714 | 3774 /reports/v3/collections?page_size=500 |
| Universal · first | 6581 | 1 | 0.7 | 0.0 | 456 | 456 | 5648 /reports/presets?report_key=collections |
| Home (again) · first | 8254 | 4 | 2.6 | 0.0 | 2326 | 1159 | 1269 /bookings/agreement-desk/list?counts_only=true; 921 /notifications/unread-count; 488 /catalogues |
| Bookings · repeat | 3451 | 2 | 9.8 | 0.0 | 5310 | 2894 | 3002 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2951 /projects?page_size=100&with_total=false |
| A booking · repeat | 1152 | 1 | 0.8 | 0.0 | 820 | 820 | 1060 /bookings/401/bundle |
| Customers · repeat | 5302 | 4 | 9.3 | 0.0 | 12758 | 4996 | 5132 /customers?page_size=24&sort=-created_at&card_segment=attent; 4006 /customers/segments; 2997 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 1635 | 3 | 4.4 | 0.0 | 1834 | 1196 | 1222 /universal/hub-figures; 495 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 271 /reports/data-quality |
| A v3 report (collections) · repeat | 702 | 1 | 0.6 | 0.0 | 4 | 4 | 392 /auth/me |
| Universal · repeat | 13047 | 3 | 117.0 | 0.0 | 388 | 324 | 5502 /notifications/unread-count; 4055 /reports/v3/collections?page_size=500; 3985 /reports/presets?report_key=collections |
| Home (again) · repeat | 1389 | 3 | 51.2 | 82.2 | 295 | 150 | 425 /home/bundle?period=month; 369 /catalogues; 264 /bookings/agreement-desk/list?counts_only=true |
