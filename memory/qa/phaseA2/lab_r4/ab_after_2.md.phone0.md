
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4716 | 2 | 1.8 | 809.5 | 432 | 327 | 488 /health; 212 /auth/login-options |
| Home (after sign-in) | 6195 | 7 | 59.4 | 500.9 | 10678 | 2426 | 2958 /auth/login; 2610 /home/bundle?period=month; 2507 /catalogues |
| Bookings · first | 2405 | 2 | 9.8 | 108.3 | 1604 | 812 | 987 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 967 /projects?page_size=100&with_total=false |
| A booking · first | 7004 | 1 | 0.8 | 1204.1 | 112 | 112 | 198 /bookings/401/bundle |
| Customers · first | 7684 | 5 | 10.4 | 26.3 | 10224 | 4717 | 4782 /customers?page_size=24&sort=-created_at&card_segment=attent; 3158 /customers/segments; 2828 /customers?page_size=1&with_total=true |
| Masters · first | 230 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7908 | 4 | 5.2 | 52.0 | 10647 | 7307 | 7381 /universal/hub-figures; 2664 /reports/v3; 1600 /notifications/unread-count |
| A v3 report (collections) · first | 3270 | 1 | 116.1 | 79.7 | 1592 | 1592 | 2571 /reports/v3/collections?page_size=500 |
| Universal · first | 5558 | 1 | 0.7 | 0.0 | 859 | 859 | 4549 /reports/presets?report_key=collections |
| Home (again) · first | 10077 | 7 | 34.1 | 82.2 | 5886 | 2895 | 3246 /home/bundle?period=month; 1626 /bookings/agreement-desk/list?counts_only=true; 1091 /auth/me |
| Bookings · repeat | 3244 | 2 | 9.8 | 0.0 | 5469 | 2761 | 2935 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2902 /projects?page_size=100&with_total=false |
| A booking · repeat | 305 | 1 | 0.8 | 0.0 | 65 | 65 | 191 /bookings/401/bundle |
| Customers · repeat | 284 | 4 | 1.4 | 0.0 | 0 | 0 | 200 /customers?page_size=24&sort=-created_at&card_segment=attent; 198 /customers/segments; 197 /customers?page_size=1&with_total=true |
| Masters · repeat | 5962 | 4 | 10.1 | 0.0 | 11561 | 5105 | 5393 /customers?page_size=24&sort=-created_at&card_segment=attent; 3550 /customers/segments; 3064 /customers?page_size=1&with_total=true |
| Reports · repeat | 218 | 1 | 0.3 | 0.0 | 0 | 0 | 156 /universal/hub-figures |
| A v3 report (collections) · repeat | 17577 | 4 | 118.0 | 0.0 | 5678 | 3243 | 6491 /reports/v3/collections?page_size=500; 6321 /auth/me; 3848 /reports/presets?report_key=collections |
| Universal · repeat | 1695 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 2951 | 5 | 55.3 | 0.0 | 3284 | 2050 | 2257 /home/bundle?period=month; 794 /bookings/agreement-desk/list?counts_only=true; 435 /catalogues |
