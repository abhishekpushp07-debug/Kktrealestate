
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7506 | 2 | 1.8 | 989.0 | 1529 | 1436 | 2375 /auth/login-options; 281 /health |
| Home (after sign-in) | 4093 | 7 | 59.6 | 181.3 | 3806 | 1678 | 2007 /auth/login; 1210 /bootstrap; 584 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2892 | 2 | 9.9 | 107.8 | 1906 | 1004 | 1109 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1076 /projects?page_size=100&with_total=false |
| A booking · first | 7710 | 1 | 0.8 | 1203.9 | 369 | 369 | 393 /bookings/401/bundle |
| Customers · first | 3381 | 4 | 10.1 | 25.8 | 5521 | 2599 | 2688 /customers?page_size=24&sort=-created_at&card_segment=attent; 2286 /customers/segments; 683 /customers?page_size=1&with_total=true |
| Masters · first | 388 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7411 | 2 | 3.1 | 51.3 | 438 | 258 | 300 /notifications/unread-count; 217 /auth/me |
| A v3 report (collections) · first | 4257 | 1 | 115.5 | 79.2 | 2392 | 2392 | 3570 /reports/v3/collections?page_size=500 |
| Universal · first | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 10812 | 7 | 53.8 | 0.0 | 6548 | 4146 | 4688 /home/bundle?period=month; 1435 /bookings/agreement-desk/list?counts_only=true; 872 /catalogues |
| Bookings · repeat | 2419 | 2 | 6.9 | 0.0 | 2164 | 1334 | 1693 /projects?page_size=100&with_total=false; 1170 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 389 | 1 | 0.8 | 0.0 | 20 | 20 | 204 /bookings/401/bundle |
| Customers · repeat | 3024 | 4 | 4.0 | 0.0 | 5698 | 2604 | 2801 /customers?page_size=24&sort=-created_at&card_segment=attent; 2281 /customers/segments; 1074 /customers?page_size=1&with_total=true |
| Masters · repeat | 32 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4317 | 2 | 3.0 | 0.0 | 5441 | 3069 | 3605 /reports/data-quality; 2687 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 120 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 169 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 110 | 0 | 0.0 | 0.0 | 0 | 0 |  |
