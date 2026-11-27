
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4830 | 2 | 1.8 | 809.4 | 280 | 219 | 481 /health; 249 /auth/login-options |
| Home (after sign-in) | 6467 | 7 | 59.0 | 501.1 | 6993 | 1721 | 2502 /auth/login; 2191 /catalogues; 2011 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2696 | 2 | 9.8 | 108.3 | 1997 | 1021 | 1528 /projects?page_size=100&with_total=false; 1033 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7206 | 1 | 0.8 | 1204.1 | 156 | 156 | 349 /bookings/401/bundle |
| Customers · first | 5668 | 4 | 10.0 | 26.3 | 9776 | 4881 | 5106 /customers?page_size=24&sort=-created_at&card_segment=attent; 4056 /customers?page_size=1&with_total=true; 922 /customers/segments |
| Masters · first | 307 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5756 | 2 | 3.2 | 52.0 | 1012 | 582 | 958 /notifications/unread-count; 646 /auth/me |
| A v3 report (collections) · first | 3925 | 1 | 115.5 | 79.7 | 2459 | 2459 | 3230 /reports/v3/collections?page_size=500 |
| Universal · first | 9702 | 1 | 0.7 | 0.0 | 973 | 973 | 5350 /reports/presets?report_key=collections |
| Home (again) · first | 3845 | 3 | 30.2 | 82.2 | 4544 | 2700 | 2959 /home/bundle?period=month; 1280 /bookings/agreement-desk/list?counts_only=true; 707 /catalogues |
| Bookings · repeat | 2089 | 3 | 7.4 | 0.0 | 3449 | 1567 | 1700 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1556 /projects?page_size=100&with_total=false; 759 /auth/me |
| A booking · repeat | 592 | 2 | 1.5 | 0.0 | 239 | 189 | 411 /notifications/unread-count; 298 /bookings/401/bundle |
| Customers · repeat | 5610 | 4 | 4.0 | 0.0 | 13690 | 5436 | 5485 /customers?page_size=24&sort=-created_at&card_segment=attent; 3899 /customers/segments; 3312 /customers?page_size=1&with_total=true |
| Masters · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 80 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 852 | 2 | 3.0 | 0.0 | 628 | 503 | 585 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 294 /reports/data-quality |
| Universal · repeat | 5018 | 2 | 116.3 | 0.0 | 53 | 47 | 3771 /reports/v3/collections?page_size=500; 3747 /reports/presets?report_key=collections |
| Home (again) · repeat | 7268 | 5 | 31.5 | 0.0 | 380 | 168 | 546 /auth/me; 341 /home/bundle?period=month; 317 /notifications/unread-count |
