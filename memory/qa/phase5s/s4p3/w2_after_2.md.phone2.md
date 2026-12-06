
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6590 | 2 | 1.8 | 989.0 | 836 | 834 | 1096 /health; 1013 /auth/login-options |
| Home (after sign-in) | 4272 | 7 | 59.3 | 308.7 | 5351 | 1405 | 1803 /home/bundle?period=month; 1479 /auth/login; 1395 /catalogues |
| Bookings · first | 4376 | 2 | 9.8 | 107.8 | 4886 | 2488 | 3022 /projects?page_size=100&with_total=false; 2492 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7305 | 1 | 0.8 | 1203.9 | 106 | 106 | 214 /bookings/401/bundle |
| Customers · first | 2791 | 4 | 10.1 | 25.8 | 4149 | 1985 | 2277 /customers?page_size=24&sort=-created_at&card_segment=attent; 1878 /customers/segments; 597 /customers?page_size=1&with_total=true |
| Masters · first | 317 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8597 | 3 | 4.5 | 51.3 | 8341 | 7712 | 7885 /universal/hub-figures; 808 /notifications/unread-count; 201 /auth/me |
| A v3 report (collections) · first | 2823 | 1 | 115.8 | 79.2 | 1406 | 1406 | 2095 /reports/v3/collections?page_size=500 |
| Universal · first | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 8714 | 4 | 30.7 | 82.2 | 4620 | 2927 | 3136 /home/bundle?period=month; 803 /bookings/agreement-desk/list?counts_only=true; 708 /catalogues |
| Bookings · repeat | 2106 | 3 | 10.5 | 0.0 | 1029 | 738 | 977 /projects?page_size=100&with_total=false; 302 /notifications/unread-count; 208 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 363 | 1 | 0.8 | 0.0 | 74 | 74 | 186 /bookings/401/bundle |
| Customers · repeat | 3114 | 4 | 4.0 | 0.0 | 5126 | 2974 | 2994 /customers?page_size=24&sort=-created_at&card_segment=attent; 1264 /customers/segments; 794 /customers?page_size=1&with_total=true |
| Masters · repeat | 87 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8104 | 3 | 4.4 | 0.0 | 10712 | 7420 | 7509 /universal/hub-figures; 2026 /reports/data-quality; 1510 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 94 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 114 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 9991 | 7 | 147.6 | 0.0 | 2130 | 837 | 7505 /reports/v3/collections?page_size=500; 7432 /reports/presets?report_key=collections; 753 /catalogues |
