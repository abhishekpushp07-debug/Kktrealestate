
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4914 | 2 | 1.8 | 809.5 | 837 | 812 | 1026 /health; 201 /auth/login-options |
| Home (after sign-in) | 7606 | 7 | 59.4 | 500.9 | 13310 | 3190 | 3831 /catalogues; 3572 /home/bundle?period=month; 3131 /bootstrap |
| Bookings · first | 2587 | 2 | 9.8 | 108.3 | 1922 | 980 | 1101 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1042 /projects?page_size=100&with_total=false |
| A booking · first | 7403 | 1 | 0.8 | 1204.1 | 507 | 507 | 588 /bookings/401/bundle |
| Customers · first | 6362 | 4 | 10.0 | 26.3 | 10975 | 5391 | 5898 /customers?page_size=24&sort=-created_at&card_segment=attent; 3310 /customers/segments; 2596 /customers?page_size=1&with_total=true |
| Masters · first | 221 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5435 | 3 | 4.4 | 52.0 | 4837 | 4751 | 4852 /universal/hub-figures; 193 /auth/me; 159 /notifications/unread-count |
| A v3 report (collections) · first | 3126 | 1 | 116.0 | 79.7 | 1757 | 1757 | 2445 /reports/v3/collections?page_size=500 |
| Universal · first | 6309 | 1 | 0.7 | 0.0 | 438 | 438 | 5211 /reports/presets?report_key=collections |
| Home (again) · first | 9265 | 4 | 30.8 | 0.0 | 5131 | 3552 | 4113 /home/bundle?period=month; 1070 /bookings/agreement-desk/list?counts_only=true; 803 /catalogues |
| Bookings · repeat | 1802 | 3 | 10.5 | 0.0 | 2410 | 1285 | 1352 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 849 /projects?page_size=100&with_total=false; 462 /notifications/unread-count |
| A booking · repeat | 948 | 1 | 0.8 | 0.0 | 496 | 496 | 846 /bookings/401/bundle |
| Customers · repeat | 6235 | 4 | 9.3 | 0.0 | 12843 | 5844 | 6127 /customers?page_size=24&sort=-created_at&card_segment=attent; 4098 /customers/segments; 3220 /customers?page_size=1&with_total=true |
| Masters · repeat | 74 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 608 | 4 | 1.4 | 0.0 | 0 | 0 | 269 /reports/data-quality; 251 /reports/activity?from_date=2026-04-01&to_date=2026-11-28; 213 /universal/hub-figures |
| A v3 report (collections) · repeat | 7867 | 5 | 5.1 | 0.0 | 9921 | 4900 | 7268 /universal/hub-figures; 7265 /reports/activity?from_date=2026-04-01&to_date=2026-11-28; 7122 /reports/data-quality |
| Universal · repeat | 12245 | 8 | 410.0 | 82.2 | 12980 | 4503 | 5518 /universal/run; 4761 /catalogues; 2941 /reports/v3/collections?page_size=500 |
| Home (again) · repeat | 7001 | 2 | 29.8 | 0.0 | 6985 | 5877 | 6093 /home/bundle?period=month; 1235 /bookings/agreement-desk/list?counts_only=true |
