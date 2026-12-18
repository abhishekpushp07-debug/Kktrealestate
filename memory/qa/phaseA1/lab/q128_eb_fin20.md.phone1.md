
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4831 | 2 | 1.8 | 809.5 | 123 | 109 | 385 /health; 351 /auth/login-options |
| Home (after sign-in) | 7879 | 7 | 59.0 | 500.9 | 16855 | 4084 | 4286 /home/bundle?period=month; 3314 /bootstrap; 3281 /catalogues |
| Bookings · first | 3663 | 2 | 9.8 | 108.3 | 3687 | 1877 | 2079 /projects?page_size=100&with_total=false; 2075 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7487 | 1 | 0.8 | 1204.1 | 386 | 386 | 500 /bookings/401/bundle |
| Customers · first | 5985 | 4 | 10.1 | 26.3 | 12583 | 4038 | 5487 /customers?page_size=24&sort=-created_at&card_segment=attent; 4585 /customers/segments; 3684 /customers?page_size=1&with_total=true |
| Masters · first | 227 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5887 | 5 | 5.6 | 52.0 | 8766 | 4905 | 5081 /universal/hub-figures; 3308 /reports/v3; 421 /auth/me |
| A v3 report (collections) · first | 2767 | 1 | 115.8 | 79.7 | 1433 | 1433 | 2078 /reports/v3/collections?page_size=500 |
| Universal · first | 9937 | 1 | 0.7 | 0.0 | 1720 | 1720 | 5216 /reports/presets?report_key=collections |
| Home (again) · first | 6650 | 5 | 31.3 | 82.2 | 9459 | 5140 | 6075 /home/bundle?period=month; 2486 /bookings/agreement-desk/list?counts_only=true; 1768 /catalogues |
| Bookings · repeat | 3007 | 2 | 6.8 | 0.0 | 4627 | 2323 | 2469 /projects?page_size=100&with_total=false; 2388 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 563 | 1 | 0.8 | 0.0 | 237 | 237 | 480 /bookings/401/bundle |
| Customers · repeat | 6077 | 4 | 4.0 | 0.0 | 16265 | 5857 | 5982 /customers?page_size=24&sort=-created_at&card_segment=attent; 5240 /customers/segments; 4519 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2195 | 3 | 4.4 | 0.0 | 2870 | 1937 | 1946 /universal/hub-figures; 631 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 398 /reports/data-quality |
| A v3 report (collections) · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16454 | 8 | 389.7 | 0.0 | 2158 | 1724 | 7159 /auth/me; 3852 /reports/v3/collections?page_size=500; 3803 /reports/presets?report_key=collections |
| Home (again) · repeat | 957 | 2 | 29.3 | 0.0 | 379 | 278 | 334 /home/bundle?period=month; 305 /bookings/agreement-desk/list?counts_only=true |
