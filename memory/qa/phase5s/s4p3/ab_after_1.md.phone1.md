
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6250 | 2 | 1.8 | 989.0 | 21 | 12 | 971 /auth/login-options; 293 /health |
| Home (after sign-in) | 9206 | 7 | 59.2 | 307.6 | 15838 | 6947 | 7267 /home/bundle?period=month; 3948 /catalogues; 1896 /bootstrap |
| Bookings · first | 2462 | 2 | 9.8 | 107.8 | 1265 | 647 | 806 /projects?page_size=100&with_total=false; 799 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7326 | 1 | 0.8 | 1203.9 | 227 | 227 | 439 /bookings/401/bundle |
| Customers · first | 4082 | 4 | 10.1 | 25.8 | 7226 | 3333 | 3577 /customers?page_size=24&sort=-created_at&card_segment=attent; 2116 /customers/segments; 1531 /customers?page_size=1&with_total=true |
| Masters · first | 223 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 2551 | 2 | 3.2 | 51.3 | 1684 | 921 | 1298 /auth/me; 1045 /notifications/unread-count |
| A v3 report (collections) · first | 4043 | 1 | 116.0 | 79.2 | 2372 | 2372 | 3229 /reports/v3/collections?page_size=500 |
| Universal · first | 10792 | 1 | 0.7 | 0.0 | 701 | 701 | 6039 /reports/presets?report_key=collections |
| Home (again) · first | 5457 | 5 | 31.7 | 82.2 | 7254 | 3744 | 4700 /home/bundle?period=month; 2216 /bookings/agreement-desk/list?counts_only=true; 1702 /catalogues |
| Bookings · repeat | 3065 | 2 | 6.8 | 0.0 | 4274 | 2296 | 2608 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2270 /projects?page_size=100&with_total=false |
| A booking · repeat | 767 | 1 | 0.8 | 0.0 | 417 | 417 | 615 /bookings/401/bundle |
| Customers · repeat | 6103 | 4 | 4.0 | 0.0 | 11164 | 5810 | 5975 /customers?page_size=24&sort=-created_at&card_segment=attent; 3468 /customers/segments; 2158 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4247 | 2 | 3.0 | 0.0 | 4264 | 2379 | 2615 /reports/data-quality; 2070 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 816 | 1 | 0.6 | 0.0 | 512 | 512 | 605 /auth/me |
| Universal · repeat | 21718 | 5 | 120.6 | 0.0 | 3176 | 1496 | 5131 /catalogues; 4892 /reports/v3/collections?page_size=500; 4812 /reports/presets?report_key=collections |
| Home (again) · repeat | 7287 | 3 | 30.6 | 0.0 | 8521 | 6679 | 6983 /home/bundle?period=month; 1726 /bookings/agreement-desk/list?counts_only=true; 342 /auth/me |
