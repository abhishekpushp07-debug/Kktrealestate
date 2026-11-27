
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4972 | 2 | 1.8 | 809.5 | 269 | 186 | 291 /health; 203 /auth/login-options |
| Home (after sign-in) | 11885 | 7 | 59.3 | 501.0 | 18581 | 7462 | 7914 /home/bundle?period=month; 4660 /catalogues; 3275 /auth/login |
| Bookings · first | 4405 | 2 | 9.8 | 108.3 | 4587 | 2665 | 2895 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2108 /projects?page_size=100&with_total=false |
| A booking · first | 7331 | 1 | 0.8 | 1204.1 | 264 | 264 | 514 /bookings/401/bundle |
| Customers · first | 6787 | 6 | 12.8 | 26.3 | 11575 | 5190 | 5293 /customers?page_size=24&sort=-created_at&card_segment=attent; 3441 /customers/segments; 2193 /customers?page_size=1&with_total=true |
| Masters · first | 1348 | 1 | 0.7 | 5.5 | 373 | 373 | 785 /notifications/unread-count |
| Reports · first | 4324 | 3 | 2.5 | 52.0 | 4350 | 3497 | 3727 /universal/hub-figures; 1111 /reports/v3; 156 /reports/v3 |
| A v3 report (collections) · first | 1885 | 1 | 115.7 | 79.7 | 416 | 416 | 1194 /reports/v3/collections?page_size=500 |
| Universal · first | 6631 | 1 | 0.7 | 0.0 | 408 | 408 | 5512 /reports/presets?report_key=collections |
| Home (again) · first | 6759 | 4 | 23.7 | 0.0 | 3793 | 1805 | 2263 /catalogues; 1103 /bookings/agreement-desk/list?counts_only=true; 691 /notifications/unread-count |
| Bookings · repeat | 1390 | 2 | 6.8 | 0.0 | 1527 | 771 | 975 /projects?page_size=100&with_total=false; 902 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 339 | 1 | 0.3 | 0.0 | 0 | 0 | 263 /bookings/401/bundle |
| Customers · repeat | 3403 | 5 | 10.1 | 0.0 | 7751 | 3134 | 3290 /customers?page_size=24&sort=-created_at&card_segment=attent; 2643 /customers/segments; 1797 /customers?page_size=1&with_total=true |
| Masters · repeat | 73 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 1074 | 3 | 4.3 | 0.0 | 1280 | 689 | 778 /universal/hub-figures; 675 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 182 /reports/data-quality |
| A v3 report (collections) · repeat | 5332 | 3 | 117.0 | 0.0 | 52 | 36 | 3147 /reports/v3/collections?page_size=500; 3123 /reports/presets?report_key=collections; 180 /auth/me |
| Universal · repeat | 7373 | 1 | 0.7 | 0.0 | 23 | 23 | 652 /notifications/unread-count |
| Home (again) · repeat | 2233 | 3 | 30.3 | 82.2 | 529 | 304 | 494 /home/bundle?period=month; 296 /bookings/agreement-desk/list?counts_only=true; 292 /catalogues |
