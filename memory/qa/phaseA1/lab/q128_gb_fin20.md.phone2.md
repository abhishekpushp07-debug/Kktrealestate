
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4721 | 2 | 1.4 | 809.4 | 638 | 638 | 981 /health; 199 /auth/login-options |
| Home (after sign-in) | 5729 | 7 | 59.2 | 501.0 | 6010 | 1980 | 2236 /catalogues; 2208 /home/bundle?period=month; 1698 /bootstrap |
| Bookings · first | 1664 | 2 | 9.8 | 108.3 | 323 | 190 | 565 /projects?page_size=100&with_total=false; 193 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7181 | 1 | 0.8 | 1204.1 | 82 | 82 | 294 /bookings/401/bundle |
| Customers · first | 6374 | 4 | 10.0 | 26.3 | 12643 | 4958 | 5889 /customers?page_size=24&sort=-created_at&card_segment=attent; 3908 /customers/segments; 3825 /customers?page_size=1&with_total=true |
| Masters · first | 262 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5694 | 2 | 3.1 | 52.0 | 941 | 827 | 997 /notifications/unread-count; 299 /auth/me |
| A v3 report (collections) · first | 3580 | 1 | 115.7 | 79.7 | 2110 | 2110 | 2945 /reports/v3/collections?page_size=500 |
| Universal · first | 6161 | 1 | 0.7 | 0.0 | 224 | 224 | 5504 /reports/presets?report_key=collections |
| Home (again) · first | 9745 | 4 | 30.6 | 0.0 | 8450 | 3494 | 3995 /home/bundle?period=month; 2992 /bookings/agreement-desk/list?counts_only=true; 2591 /catalogues |
| Bookings · repeat | 2115 | 3 | 10.5 | 0.0 | 2938 | 1335 | 1571 /projects?page_size=100&with_total=false; 1463 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 478 /notifications/unread-count |
| A booking · repeat | 927 | 1 | 0.8 | 0.0 | 498 | 498 | 828 /bookings/401/bundle |
| Customers · repeat | 3820 | 4 | 4.0 | 0.0 | 6494 | 3456 | 3701 /customers?page_size=24&sort=-created_at&card_segment=attent; 2454 /customers/segments; 1374 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 6445 | 3 | 120.4 | 0.0 | 6599 | 5578 | 5985 /reports/v3; 4302 /reports/v3/collections?page_size=500; 4274 /reports/presets?report_key=collections |
| Universal · repeat | 8299 | 2 | 1.3 | 0.0 | 31 | 28 | 740 /auth/me; 684 /notifications/unread-count |
| Home (again) · repeat | 2669 | 3 | 29.9 | 82.2 | 131 | 103 | 327 /home/bundle?period=month; 227 /bookings/agreement-desk/list?counts_only=true; 223 /catalogues |
