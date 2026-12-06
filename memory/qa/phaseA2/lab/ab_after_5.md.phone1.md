
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4829 | 2 | 1.8 | 809.5 | 765 | 740 | 1086 /health; 175 /auth/login-options |
| Home (after sign-in) | 7533 | 7 | 59.4 | 500.7 | 13550 | 3130 | 3796 /catalogues; 3502 /home/bundle?period=month; 3111 /bootstrap |
| Bookings · first | 2677 | 2 | 9.8 | 108.3 | 1870 | 966 | 1161 /projects?page_size=100&with_total=false; 1156 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7426 | 1 | 0.8 | 1204.1 | 513 | 513 | 619 /bookings/401/bundle |
| Customers · first | 6287 | 4 | 10.0 | 26.3 | 10923 | 5348 | 5881 /customers?page_size=24&sort=-created_at&card_segment=attent; 3355 /customers/segments; 2565 /customers?page_size=1&with_total=true |
| Masters · first | 276 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5562 | 3 | 4.4 | 52.0 | 5207 | 4869 | 4970 /universal/hub-figures; 335 /auth/me; 198 /notifications/unread-count |
| A v3 report (collections) · first | 3125 | 1 | 116.0 | 79.7 | 1748 | 1748 | 2502 /reports/v3/collections?page_size=500 |
| Universal · first | 9337 | 1 | 0.7 | 0.0 | 439 | 439 | 4988 /reports/presets?report_key=collections |
| Home (again) · first | 6337 | 4 | 30.8 | 82.2 | 6521 | 4050 | 4403 /home/bundle?period=month; 1314 /bookings/agreement-desk/list?counts_only=true; 1059 /catalogues |
| Bookings · repeat | 1801 | 3 | 10.5 | 0.0 | 2460 | 1286 | 1366 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 867 /projects?page_size=100&with_total=false; 521 /notifications/unread-count |
| A booking · repeat | 959 | 1 | 0.8 | 0.0 | 484 | 484 | 793 /bookings/401/bundle |
| Customers · repeat | 6192 | 4 | 9.3 | 0.0 | 12762 | 5757 | 6070 /customers?page_size=24&sort=-created_at&card_segment=attent; 4085 /customers/segments; 3602 /customers?page_size=1&with_total=true |
| Masters · repeat | 31 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7860 | 3 | 4.4 | 0.0 | 13144 | 7300 | 7580 /universal/hub-figures; 5111 /reports/data-quality; 1346 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 34 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6091 | 2 | 116.6 | 0.0 | 769 | 676 | 4767 /reports/v3/collections?page_size=500; 4706 /reports/presets?report_key=collections |
| Home (again) · repeat | 14489 | 4 | 51.9 | 0.0 | 5313 | 3619 | 3917 /home/bundle?period=month; 1516 /notifications/unread-count; 971 /bookings/agreement-desk/list?counts_only=true |
