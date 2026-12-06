
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4890 | 2 | 1.8 | 809.5 | 590 | 512 | 791 /health; 269 /auth/login-options |
| Home (after sign-in) | 7741 | 7 | 59.2 | 501.0 | 12408 | 3674 | 3890 /home/bundle?period=month; 3019 /auth/login; 2791 /catalogues |
| Bookings · first | 1969 | 2 | 9.7 | 108.3 | 724 | 367 | 872 /projects?page_size=100&with_total=false; 465 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7852 | 1 | 0.8 | 1204.1 | 707 | 707 | 910 /bookings/401/bundle |
| Customers · first | 5674 | 4 | 10.0 | 26.3 | 11793 | 4904 | 5246 /customers?page_size=24&sort=-created_at&card_segment=attent; 3471 /customers/segments; 2961 /customers?page_size=1&with_total=true |
| Masters · first | 232 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8553 | 3 | 4.5 | 52.0 | 8234 | 7628 | 7988 /universal/hub-figures; 507 /notifications/unread-count; 376 /auth/me |
| A v3 report (collections) · first | 881 | 1 | 0.3 | 79.7 | 0 | 0 | 251 /reports/v3/collections?page_size=500 |
| Universal · first | 4768 | 4 | 120.1 | 82.2 | 6486 | 2418 | 3204 /reports/v3/collections?page_size=500; 2295 /universal/meta; 1710 /catalogues |
| Home (again) · first | 12053 | 4 | 2.3 | 0.0 | 4292 | 2108 | 2351 /bookings/agreement-desk/list?counts_only=true; 1584 /auth/me; 1398 /notifications/unread-count |
| Bookings · repeat | 1482 | 2 | 9.8 | 0.0 | 1809 | 905 | 1006 /projects?page_size=100&with_total=false; 1002 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 882 | 1 | 0.8 | 0.0 | 304 | 304 | 745 /bookings/401/bundle |
| Customers · repeat | 275 | 4 | 1.4 | 0.0 | 0 | 0 | 184 /customers?page_size=24&sort=-created_at&card_segment=attent; 175 /customers/segments; 173 /customers?page_size=1&with_total=true |
| Masters · repeat | 3205 | 4 | 10.1 | 0.0 | 7051 | 2631 | 2683 /customers?page_size=24&sort=-created_at&card_segment=attent; 2389 /customers/segments; 1828 /customers?page_size=1&with_total=true |
| Reports · repeat | 4629 | 3 | 4.3 | 0.0 | 4256 | 3544 | 3695 /universal/hub-figures; 624 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 221 /reports/data-quality |
| A v3 report (collections) · repeat | 89 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 109 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 7697 | 7 | 169.2 | 0.0 | 402 | 173 | 4382 /reports/v3/collections?page_size=500; 4354 /reports/presets?report_key=collections; 430 /home/bundle?period=month |
