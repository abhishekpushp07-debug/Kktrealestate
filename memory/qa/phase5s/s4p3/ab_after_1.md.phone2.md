
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6215 | 2 | 1.8 | 989.0 | 95 | 83 | 1013 /auth/login-options; 203 /health |
| Home (after sign-in) | 9389 | 7 | 59.2 | 307.7 | 16038 | 6946 | 7264 /home/bundle?period=month; 3944 /catalogues; 1967 /bootstrap |
| Bookings · first | 2451 | 2 | 9.8 | 107.8 | 1181 | 640 | 725 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 663 /projects?page_size=100&with_total=false |
| A booking · first | 7326 | 1 | 0.8 | 1203.9 | 218 | 218 | 315 /bookings/401/bundle |
| Customers · first | 4115 | 4 | 10.1 | 25.8 | 7312 | 3374 | 3608 /customers?page_size=24&sort=-created_at&card_segment=attent; 2128 /customers/segments; 1529 /customers?page_size=1&with_total=true |
| Masters · first | 217 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 2772 | 2 | 3.2 | 51.3 | 1540 | 924 | 1298 /auth/me; 889 /notifications/unread-count |
| A v3 report (collections) · first | 3969 | 1 | 116.0 | 79.2 | 2460 | 2460 | 3266 /reports/v3/collections?page_size=500 |
| Universal · first | 7259 | 1 | 0.7 | 0.0 | 708 | 708 | 6199 /reports/presets?report_key=collections |
| Home (again) · first | 9205 | 5 | 31.4 | 82.2 | 6581 | 3582 | 4503 /home/bundle?period=month; 1925 /bookings/agreement-desk/list?counts_only=true; 1417 /catalogues |
| Bookings · repeat | 2863 | 2 | 6.8 | 0.0 | 4087 | 2094 | 2374 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2104 /projects?page_size=100&with_total=false |
| A booking · repeat | 764 | 1 | 0.8 | 0.0 | 418 | 418 | 620 /bookings/401/bundle |
| Customers · repeat | 6093 | 4 | 4.0 | 0.0 | 11193 | 5795 | 5965 /customers?page_size=24&sort=-created_at&card_segment=attent; 3296 /customers/segments; 2158 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4212 | 2 | 3.0 | 0.0 | 4478 | 2434 | 2761 /reports/data-quality; 2274 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 857 | 1 | 0.6 | 0.0 | 513 | 513 | 671 /auth/me |
| Universal · repeat | 24223 | 5 | 142.1 | 0.0 | 9940 | 6370 | 7043 /catalogues; 5092 /reports/v3/collections?page_size=500; 5006 /reports/presets?report_key=collections |
| Home (again) · repeat | 7983 | 5 | 31.4 | 0.0 | 6736 | 5252 | 5562 /home/bundle?period=month; 1259 /bookings/agreement-desk/list?counts_only=true; 389 /auth/me |
