
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4884 | 2 | 1.8 | 809.5 | 206 | 118 | 396 /health; 203 /auth/login-options |
| Home (after sign-in) | 11888 | 12 | 39.4 | 501.0 | 14384 | 7362 | 7587 /home/bundle?period=month; 3628 /auth/login; 1805 /bootstrap |
| Bookings · first | 4468 | 3 | 31.5 | 108.3 | 6041 | 2669 | 2967 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2963 /projects?page_size=100&with_total=false; 1221 /catalogues |
| A booking · first | 7354 | 1 | 0.8 | 1204.1 | 233 | 233 | 522 /bookings/401/bundle |
| Customers · first | 5702 | 5 | 12.5 | 26.3 | 10422 | 4829 | 5178 /customers?page_size=24&sort=-created_at&card_segment=attent; 3386 /customers/segments; 2285 /customers?page_size=1&with_total=true |
| Masters · first | 227 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6665 | 3 | 2.8 | 52.0 | 9366 | 5972 | 6119 /universal/hub-figures; 4147 /reports/v3; 628 /notifications/unread-count |
| A v3 report (collections) · first | 2205 | 1 | 115.7 | 79.7 | 663 | 663 | 1591 /reports/v3/collections?page_size=500 |
| Universal · first | 7106 | 1 | 0.7 | 0.0 | 492 | 492 | 6013 /reports/presets?report_key=collections |
| Home (again) · first | 7204 | 5 | 52.6 | 82.2 | 7742 | 3166 | 3691 /catalogues; 2641 /home/bundle?period=month; 1570 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 3569 | 2 | 6.8 | 0.0 | 5533 | 2843 | 3159 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 3010 /projects?page_size=100&with_total=false |
| A booking · repeat | 431 | 1 | 0.8 | 0.0 | 180 | 180 | 359 /bookings/401/bundle |
| Customers · repeat | 4763 | 4 | 9.3 | 0.0 | 9161 | 4221 | 4608 /customers?page_size=24&sort=-created_at&card_segment=attent; 2712 /customers/segments; 2323 /customers?page_size=1&with_total=true |
| Masters · repeat | 55 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 1507 | 3 | 4.3 | 0.0 | 1636 | 1247 | 1254 /universal/hub-figures; 349 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 167 /reports/data-quality |
| A v3 report (collections) · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16123 | 8 | 388.9 | 0.0 | 1218 | 801 | 7403 /auth/me; 4066 /reports/v3/collections?page_size=500; 4043 /reports/presets?report_key=collections |
| Home (again) · repeat | 746 | 2 | 29.4 | 0.0 | 108 | 99 | 314 /home/bundle?period=month; 161 /bookings/agreement-desk/list?counts_only=true |
