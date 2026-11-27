
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4796 | 2 | 1.8 | 809.4 | 749 | 614 | 1253 /health; 277 /auth/login-options |
| Home (after sign-in) | 7192 | 9 | 59.9 | 500.7 | 5823 | 1830 | 2959 /auth/login; 1442 /home/bundle?period=month; 1145 /catalogues |
| Bookings · first | 2861 | 2 | 9.8 | 108.3 | 2322 | 1168 | 1850 /projects?page_size=100&with_total=false; 1437 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 8105 | 1 | 0.8 | 1204.1 | 728 | 728 | 1240 /bookings/401/bundle |
| Customers · first | 5738 | 4 | 10.0 | 26.3 | 11662 | 5188 | 5312 /customers?page_size=24&sort=-created_at&card_segment=attent; 3471 /customers/segments; 2905 /customers?page_size=1&with_total=true |
| Masters · first | 297 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7574 | 3 | 4.5 | 52.0 | 8224 | 6824 | 7024 /universal/hub-figures; 1146 /auth/me; 859 /notifications/unread-count |
| A v3 report (collections) · first | 2243 | 1 | 115.5 | 79.7 | 766 | 766 | 1528 /reports/v3/collections?page_size=500 |
| Universal · first | 10139 | 1 | 0.7 | 0.0 | 806 | 806 | 5928 /reports/presets?report_key=collections |
| Home (again) · first | 3043 | 3 | 29.9 | 82.2 | 2990 | 1665 | 2152 /home/bundle?period=month; 1093 /bookings/agreement-desk/list?counts_only=true; 870 /catalogues |
| Bookings · repeat | 2721 | 4 | 8.1 | 0.0 | 3178 | 1034 | 1477 /projects?page_size=100&with_total=false; 1418 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 837 /auth/me |
| A booking · repeat | 1066 | 1 | 0.8 | 0.0 | 830 | 830 | 968 /bookings/401/bundle |
| Customers · repeat | 6385 | 4 | 4.0 | 0.0 | 13170 | 6100 | 6210 /customers?page_size=24&sort=-created_at&card_segment=attent; 3366 /customers/segments; 3125 /customers?page_size=1&with_total=true |
| Masters · repeat | 55 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7905 | 3 | 4.3 | 0.0 | 7333 | 6367 | 6581 /universal/hub-figures; 700 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 513 /reports/data-quality |
| A v3 report (collections) · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16204 | 8 | 409.8 | 0.0 | 1451 | 1304 | 3467 /reports/v3/collections?page_size=500; 3403 /reports/presets?report_key=collections; 2744 /universal/run |
| Home (again) · repeat | 843 | 2 | 29.6 | 0.0 | 380 | 223 | 392 /home/bundle?period=month; 265 /bookings/agreement-desk/list?counts_only=true |
