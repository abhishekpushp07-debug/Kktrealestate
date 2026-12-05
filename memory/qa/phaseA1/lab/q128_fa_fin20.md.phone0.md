
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4990 | 2 | 1.8 | 809.5 | 933 | 731 | 890 /health; 402 /auth/login-options |
| Home (after sign-in) | 8602 | 7 | 59.1 | 500.9 | 12504 | 4636 | 4988 /home/bundle?period=month; 3290 /catalogues; 2918 /auth/login |
| Bookings · first | 3631 | 2 | 9.8 | 108.3 | 3868 | 1976 | 2247 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2233 /projects?page_size=100&with_total=false |
| A booking · first | 7127 | 1 | 0.8 | 1204.1 | 70 | 70 | 226 /bookings/401/bundle |
| Customers · first | 3739 | 4 | 10.1 | 26.3 | 8915 | 3160 | 3246 /customers?page_size=24&sort=-created_at&card_segment=attent; 2833 /customers/segments; 2645 /customers?page_size=1&with_total=true |
| Masters · first | 228 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3947 | 2 | 3.2 | 52.0 | 2116 | 1120 | 1668 /auth/me; 1211 /notifications/unread-count |
| A v3 report (collections) · first | 3788 | 1 | 115.6 | 79.7 | 2316 | 2316 | 3104 /reports/v3/collections?page_size=500 |
| Universal · first | 6591 | 1 | 0.3 | 0.0 | 0 | 0 | 5835 /reports/presets?report_key=collections |
| Home (again) · first | 11581 | 6 | 53.4 | 82.2 | 13875 | 5228 | 5475 /catalogues; 4651 /home/bundle?period=month; 2295 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2282 | 2 | 9.8 | 0.0 | 3183 | 1691 | 1759 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1606 /projects?page_size=100&with_total=false |
| A booking · repeat | 291 | 1 | 0.3 | 0.0 | 0 | 0 | 167 /bookings/401/bundle |
| Customers · repeat | 4113 | 5 | 10.1 | 0.0 | 7043 | 3726 | 3998 /customers?page_size=24&sort=-created_at&card_segment=attent; 2498 /customers/segments; 1052 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 5601 | 1 | 1.3 | 0.0 | 5434 | 5434 | 5485 /universal/hub-figures |
| A v3 report (collections) · repeat | 818 | 2 | 3.0 | 0.0 | 371 | 365 | 397 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 204 /reports/data-quality |
| Universal · repeat | 16263 | 8 | 409.8 | 0.0 | 1286 | 903 | 7683 /auth/me; 3909 /reports/v3/collections?page_size=500; 3840 /reports/presets?report_key=collections |
| Home (again) · repeat | 812 | 2 | 29.6 | 0.0 | 389 | 209 | 415 /bookings/agreement-desk/list?counts_only=true; 411 /home/bundle?period=month |
