
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4792 | 2 | 1.8 | 683.1 | 459 | 403 | 681 /health; 292 /auth/login-options |
| Home (after sign-in) | 7964 | 7 | 59.4 | 501.0 | 13513 | 3810 | 4071 /catalogues; 3243 /home/bundle?period=month; 2796 /auth/login |
| Bookings · first | 2312 | 2 | 9.8 | 108.3 | 1274 | 642 | 914 /projects?page_size=100&with_total=false; 909 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 8045 | 1 | 0.8 | 1204.1 | 864 | 864 | 1231 /bookings/401/bundle |
| Customers · first | 6341 | 4 | 10.1 | 26.3 | 12910 | 5735 | 5922 /customers?page_size=24&sort=-created_at&card_segment=attent; 3580 /customers/segments; 2687 /customers?page_size=1&with_total=true |
| Masters · first | 302 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 1646 | 2 | 3.1 | 52.0 | 421 | 213 | 307 /auth/me; 283 /notifications/unread-count |
| A v3 report (collections) · first | 5312 | 1 | 115.4 | 79.7 | 3383 | 3383 | 4598 /reports/v3/collections?page_size=500 |
| Universal · first | 10371 | 1 | 0.7 | 0.0 | 414 | 414 | 6035 /reports/presets?report_key=collections |
| Home (again) · first | 8478 | 5 | 52.9 | 82.2 | 13602 | 6081 | 6785 /home/bundle?period=month; 4593 /catalogues; 2215 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2176 | 2 | 9.9 | 0.0 | 2571 | 1318 | 1401 /projects?page_size=100&with_total=false; 1327 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 479 | 1 | 0.8 | 0.0 | 294 | 294 | 376 /bookings/401/bundle |
| Customers · repeat | 3874 | 4 | 9.3 | 0.0 | 7663 | 3640 | 3745 /customers?page_size=24&sort=-created_at&card_segment=attent; 1915 /customers?page_size=1&with_total=true; 1383 /customers/segments |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2780 | 3 | 4.3 | 0.0 | 3575 | 2696 | 2714 /universal/hub-figures; 784 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 280 /reports/data-quality |
| A v3 report (collections) · repeat | 99 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 117 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 6167 | 6 | 147.3 | 0.0 | 628 | 217 | 4539 /reports/v3/collections?page_size=500; 4512 /reports/presets?report_key=collections; 373 /home/bundle?period=month |
