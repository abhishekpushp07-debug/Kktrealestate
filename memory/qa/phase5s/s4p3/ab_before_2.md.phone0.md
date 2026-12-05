
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6212 | 2 | 1.8 | 989.0 | 217 | 117 | 989 /auth/login-options; 276 /health |
| Home (after sign-in) | 6521 | 7 | 59.6 | 307.7 | 10952 | 3400 | 3783 /home/bundle?period=month; 2120 /auth/login; 1907 /bootstrap |
| Bookings · first | 2894 | 2 | 9.9 | 107.8 | 2451 | 1246 | 1333 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1301 /projects?page_size=100&with_total=false |
| A booking · first | 7308 | 1 | 0.8 | 1203.9 | 49 | 49 | 300 /bookings/401/bundle |
| Customers · first | 3890 | 4 | 10.1 | 25.8 | 6853 | 2926 | 3390 /customers?page_size=24&sort=-created_at&card_segment=attent; 2137 /customers/segments; 1829 /customers?page_size=1&with_total=true |
| Masters · first | 229 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7787 | 3 | 4.5 | 51.3 | 7786 | 7131 | 7198 /universal/hub-figures; 1010 /auth/me; 294 /notifications/unread-count |
| A v3 report (collections) · first | 2820 | 1 | 115.8 | 79.2 | 1160 | 1160 | 2115 /reports/v3/collections?page_size=500 |
| Universal · first | 7336 | 1 | 0.7 | 0.0 | 302 | 302 | 6140 /reports/presets?report_key=collections |
| Home (again) · first | 10568 | 4 | 30.9 | 82.2 | 5891 | 3507 | 3873 /home/bundle?period=month; 1367 /bookings/agreement-desk/list?counts_only=true; 1009 /catalogues |
| Bookings · repeat | 1992 | 3 | 7.5 | 0.0 | 2730 | 1260 | 1462 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1344 /projects?page_size=100&with_total=false; 452 /notifications/unread-count |
| A booking · repeat | 838 | 1 | 0.8 | 0.0 | 518 | 518 | 731 /bookings/401/bundle |
| Customers · repeat | 3011 | 4 | 9.4 | 0.0 | 3462 | 2769 | 2829 /customers?page_size=24&sort=-created_at&card_segment=attent; 513 /customers?page_size=1&with_total=true; 214 /customers/segments |
| Masters · repeat | 31 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2500 | 1 | 1.6 | 0.0 | 1901 | 1901 | 2069 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 66 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 7611 | 7 | 148.3 | 0.0 | 3426 | 1381 | 5053 /reports/v3/collections?page_size=500; 5028 /reports/presets?report_key=collections; 1665 /home/bundle?period=month |
