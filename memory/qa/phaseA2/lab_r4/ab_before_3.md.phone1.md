
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4780 | 2 | 1.8 | 809.5 | 771 | 554 | 1040 /health; 287 /auth/login-options |
| Home (after sign-in) | 7657 | 10 | 60.4 | 500.8 | 10033 | 3221 | 3710 /home/bundle?period=month; 2798 /auth/login; 1800 /bootstrap |
| Bookings · first | 2690 | 2 | 9.8 | 108.3 | 2338 | 1179 | 1302 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1298 /projects?page_size=100&with_total=false |
| A booking · first | 6989 | 1 | 0.8 | 1204.1 | 75 | 75 | 200 /bookings/401/bundle |
| Customers · first | 6942 | 4 | 10.1 | 26.3 | 12557 | 6241 | 6550 /customers?page_size=24&sort=-created_at&card_segment=attent; 3745 /customers/segments; 2634 /customers?page_size=1&with_total=true |
| Masters · first | 257 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5925 | 3 | 4.4 | 52.0 | 5811 | 5204 | 5357 /universal/hub-figures; 1083 /notifications/unread-count; 201 /auth/me |
| A v3 report (collections) · first | 4510 | 1 | 115.9 | 79.7 | 2151 | 2151 | 3886 /reports/v3/collections?page_size=500 |
| Universal · first | 8446 | 1 | 0.7 | 0.0 | 99 | 99 | 4514 /reports/presets?report_key=collections |
| Home (again) · first | 5268 | 4 | 52.0 | 82.2 | 6710 | 2813 | 3270 /home/bundle?period=month; 3092 /catalogues; 1436 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 3163 | 3 | 10.5 | 0.0 | 3315 | 1548 | 1888 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1771 /projects?page_size=100&with_total=false; 464 /notifications/unread-count |
| A booking · repeat | 2083 | 1 | 0.8 | 0.0 | 1486 | 1486 | 1986 /bookings/401/bundle |
| Customers · repeat | 5148 | 4 | 9.3 | 0.0 | 8584 | 4671 | 5026 /customers?page_size=24&sort=-created_at&card_segment=attent; 2267 /customers/segments; 1305 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 18257 | 7 | 143.2 | 0.0 | 10547 | 2672 | 6381 /auth/me; 4308 /reports/v3/collections?page_size=500; 4254 /reports/presets?report_key=collections |
| Home (again) · repeat | 6296 | 2 | 1.3 | 0.0 | 1278 | 941 | 995 /bookings/agreement-desk/list?counts_only=true; 377 /auth/me |
