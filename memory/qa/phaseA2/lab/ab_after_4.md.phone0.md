
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4995 | 2 | 1.8 | 809.4 | 863 | 432 | 747 /health; 489 /auth/login-options |
| Home (after sign-in) | 8020 | 7 | 59.3 | 500.6 | 11162 | 3366 | 4301 /catalogues; 2825 /auth/login; 2468 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2790 | 2 | 9.8 | 108.3 | 2334 | 1193 | 1295 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1233 /projects?page_size=100&with_total=false |
| A booking · first | 7230 | 1 | 0.8 | 1204.1 | 360 | 360 | 431 /bookings/401/bundle |
| Customers · first | 4577 | 4 | 10.1 | 26.3 | 10258 | 3993 | 4159 /customers?page_size=24&sort=-created_at&card_segment=attent; 3481 /customers/segments; 2595 /customers?page_size=1&with_total=true |
| Masters · first | 259 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6024 | 3 | 4.5 | 52.0 | 6488 | 5332 | 5477 /universal/hub-figures; 980 /notifications/unread-count; 608 /auth/me |
| A v3 report (collections) · first | 3008 | 1 | 116.0 | 79.7 | 1681 | 1681 | 2322 /reports/v3/collections?page_size=500 |
| Universal · first | 9718 | 1 | 0.7 | 0.0 | 80 | 80 | 5223 /reports/presets?report_key=collections |
| Home (again) · first | 1094 | 3 | 1.0 | 82.2 | 0 | 0 | 218 /home/bundle?period=month; 211 /bookings/agreement-desk/list?counts_only=true; 139 /catalogues |
| Bookings · repeat | 4699 | 6 | 62.0 | 0.0 | 11062 | 2794 | 3144 /home/bundle?period=month; 2956 /catalogues; 2403 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2087 | 2 | 1.4 | 0.0 | 965 | 733 | 993 /bookings/401/bundle; 492 /notifications/unread-count |
| Customers · repeat | 5645 | 4 | 9.3 | 0.0 | 12829 | 5000 | 5542 /customers?page_size=24&sort=-created_at&card_segment=attent; 4067 /customers/segments; 3760 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7587 | 2 | 3.1 | 0.0 | 8689 | 7085 | 7211 /reports/data-quality; 2198 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5791 | 2 | 116.6 | 0.0 | 2419 | 1706 | 4333 /reports/v3/collections?page_size=500; 4311 /reports/presets?report_key=collections |
| Home (again) · repeat | 11692 | 5 | 31.5 | 0.0 | 6074 | 2864 | 3049 /home/bundle?period=month; 1384 /bookings/agreement-desk/list?counts_only=true; 819 /notifications/unread-count |
