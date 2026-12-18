
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5025 | 2 | 1.8 | 809.5 | 591 | 338 | 735 /health; 422 /auth/login-options |
| Home (after sign-in) | 8000 | 7 | 59.3 | 501.0 | 11384 | 3358 | 4313 /catalogues; 2770 /auth/login; 2517 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2776 | 2 | 9.8 | 108.3 | 2303 | 1171 | 1283 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1225 /projects?page_size=100&with_total=false |
| A booking · first | 7295 | 1 | 0.8 | 1204.1 | 430 | 430 | 513 /bookings/401/bundle |
| Customers · first | 4677 | 4 | 10.1 | 26.3 | 10421 | 4070 | 4277 /customers?page_size=24&sort=-created_at&card_segment=attent; 3614 /customers/segments; 2729 /customers?page_size=1&with_total=true |
| Masters · first | 265 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6069 | 3 | 4.5 | 52.0 | 6359 | 5318 | 5485 /universal/hub-figures; 831 /notifications/unread-count; 527 /auth/me |
| A v3 report (collections) · first | 3096 | 1 | 116.0 | 79.7 | 1688 | 1688 | 2389 /reports/v3/collections?page_size=500 |
| Universal · first | 9702 | 1 | 0.7 | 0.0 | 436 | 436 | 5126 /reports/presets?report_key=collections |
| Home (again) · first | 994 | 3 | 1.0 | 82.2 | 0 | 0 | 198 /home/bundle?period=month; 195 /bookings/agreement-desk/list?counts_only=true; 192 /catalogues |
| Bookings · repeat | 4714 | 6 | 62.0 | 0.0 | 10351 | 2621 | 3142 /home/bundle?period=month; 2881 /catalogues; 2355 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2096 | 2 | 1.4 | 0.0 | 950 | 730 | 995 /bookings/401/bundle; 477 /notifications/unread-count |
| Customers · repeat | 5860 | 4 | 9.3 | 0.0 | 13470 | 5344 | 5767 /customers?page_size=24&sort=-created_at&card_segment=attent; 4078 /customers/segments; 3604 /customers?page_size=1&with_total=true |
| Masters · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7388 | 2 | 3.1 | 0.0 | 9370 | 6796 | 7008 /reports/data-quality; 3000 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 45 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5938 | 2 | 0.7 | 0.0 | 0 | 0 | 4609 /reports/v3/collections?page_size=500; 4606 /reports/presets?report_key=collections |
| Home (again) · repeat | 4893 | 9 | 151.9 | 0.0 | 2098 | 494 | 1545 /reports/v3/collections?page_size=500; 654 /auth/me; 643 /reports/presets?report_key=collections |
