
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6302 | 2 | 1.8 | 989.0 | 509 | 507 | 903 /auth/login-options; 895 /health |
| Home (after sign-in) | 3973 | 7 | 59.3 | 309.0 | 3856 | 860 | 1488 /bookings/agreement-desk/list?counts_only=true; 1108 /auth/login; 1006 /catalogues |
| Bookings · first | 2425 | 2 | 9.8 | 107.8 | 1296 | 704 | 1274 /projects?page_size=100&with_total=false; 674 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7305 | 1 | 0.8 | 1203.9 | 112 | 112 | 190 /bookings/401/bundle |
| Customers · first | 5077 | 4 | 10.1 | 25.8 | 7335 | 4404 | 4506 /customers?page_size=24&sort=-created_at&card_segment=attent; 1841 /customers/segments; 1025 /customers?page_size=1&with_total=true |
| Masters · first | 308 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8805 | 3 | 4.5 | 51.3 | 7978 | 7519 | 7997 /universal/hub-figures; 485 /notifications/unread-count; 381 /auth/me |
| A v3 report (collections) · first | 2503 | 1 | 115.8 | 79.2 | 933 | 933 | 1674 /reports/v3/collections?page_size=500 |
| Universal · first | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 8625 | 4 | 30.9 | 82.2 | 6277 | 3910 | 4200 /home/bundle?period=month; 1707 /bookings/agreement-desk/list?counts_only=true; 1103 /catalogues |
| Bookings · repeat | 1650 | 3 | 10.5 | 0.0 | 1446 | 579 | 927 /projects?page_size=100&with_total=false; 921 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 830 /notifications/unread-count |
| A booking · repeat | 372 | 1 | 0.8 | 0.0 | 16 | 16 | 204 /bookings/401/bundle |
| Customers · repeat | 793 | 4 | 4.0 | 0.0 | 994 | 620 | 675 /customers?page_size=24&sort=-created_at&card_segment=attent; 396 /customers?page_size=1&with_total=true; 189 /customers/segments |
| Masters · repeat | 24 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8077 | 3 | 4.4 | 0.0 | 9550 | 7408 | 7494 /universal/hub-figures; 1218 /reports/activity?from_date=2026-04-01&to_date=2026-11-26; 1189 /reports/data-quality |
| A v3 report (collections) · repeat | 79 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16017 | 8 | 389.6 | 0.0 | 7184 | 3485 | 7693 /reports/v3/collections?page_size=500; 7617 /reports/presets?report_key=collections; 5009 /universal/run |
| Home (again) · repeat | 2170 | 2 | 29.6 | 0.0 | 1539 | 1287 | 1458 /home/bundle?period=month; 352 /bookings/agreement-desk/list?counts_only=true |
