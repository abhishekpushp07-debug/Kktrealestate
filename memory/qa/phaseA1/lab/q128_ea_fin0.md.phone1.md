
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4979 | 2 | 1.8 | 809.5 | 279 | 191 | 393 /health; 203 /auth/login-options |
| Home (after sign-in) | 11919 | 7 | 59.1 | 500.8 | 18533 | 7468 | 7966 /home/bundle?period=month; 4584 /catalogues; 3244 /auth/login |
| Bookings · first | 4398 | 2 | 9.8 | 108.3 | 4068 | 2650 | 2850 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1865 /projects?page_size=100&with_total=false |
| A booking · first | 7393 | 1 | 0.8 | 1204.1 | 290 | 290 | 524 /bookings/401/bundle |
| Customers · first | 6786 | 6 | 12.8 | 26.3 | 12448 | 5165 | 5289 /customers?page_size=24&sort=-created_at&card_segment=attent; 3486 /customers/segments; 3106 /customers?page_size=1&with_total=true |
| Masters · first | 1352 | 1 | 0.7 | 5.5 | 470 | 470 | 795 /notifications/unread-count |
| Reports · first | 4504 | 2 | 2.1 | 52.0 | 4569 | 3680 | 3921 /universal/hub-figures; 924 /reports/v3 |
| A v3 report (collections) · first | 3228 | 1 | 115.7 | 79.7 | 1806 | 1806 | 2592 /reports/v3/collections?page_size=500 |
| Universal · first | 6909 | 1 | 0.7 | 0.0 | 491 | 491 | 5704 /reports/presets?report_key=collections |
| Home (again) · first | 7418 | 4 | 23.7 | 82.2 | 4295 | 1983 | 2726 /catalogues; 1405 /bookings/agreement-desk/list?counts_only=true; 943 /notifications/unread-count |
| Bookings · repeat | 1404 | 2 | 6.8 | 0.0 | 1404 | 707 | 904 /projects?page_size=100&with_total=false; 811 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 992 | 1 | 0.8 | 0.0 | 732 | 732 | 903 /bookings/401/bundle |
| Customers · repeat | 3218 | 4 | 9.3 | 0.0 | 7398 | 2959 | 3119 /customers?page_size=24&sort=-created_at&card_segment=attent; 2489 /customers/segments; 2053 /customers?page_size=1&with_total=true |
| Masters · repeat | 79 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 5157 | 5 | 8.9 | 0.0 | 5852 | 4690 | 4718 /reports/v3; 903 /universal/hub-figures; 286 /reports/activity?from_date=2026-04-01&to_date=2026-11-27 |
| A v3 report (collections) · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 14774 | 7 | 388.2 | 0.0 | 510 | 400 | 7283 /notifications/unread-count; 3403 /reports/v3/collections?page_size=500; 3378 /reports/presets?report_key=collections |
| Home (again) · repeat | 609 | 2 | 29.4 | 0.0 | 93 | 83 | 320 /home/bundle?period=month; 168 /bookings/agreement-desk/list?counts_only=true |
