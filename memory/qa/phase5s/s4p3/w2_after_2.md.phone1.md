
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6510 | 2 | 1.8 | 989.0 | 503 | 501 | 903 /auth/login-options; 886 /health |
| Home (after sign-in) | 4191 | 7 | 59.3 | 309.0 | 3666 | 1283 | 1396 /auth/login; 1202 /bookings/agreement-desk/list?counts_only=true; 793 /bootstrap |
| Bookings · first | 2605 | 2 | 9.8 | 107.8 | 1090 | 768 | 810 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 475 /projects?page_size=100&with_total=false |
| A booking · first | 7201 | 1 | 0.8 | 1203.9 | 68 | 68 | 192 /bookings/401/bundle |
| Customers · first | 3334 | 4 | 10.1 | 25.8 | 5332 | 2545 | 2714 /customers?page_size=24&sort=-created_at&card_segment=attent; 1716 /customers/segments; 996 /customers?page_size=1&with_total=true |
| Masters · first | 300 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8025 | 3 | 4.5 | 51.3 | 8153 | 7305 | 7335 /universal/hub-figures; 677 /auth/me; 298 /notifications/unread-count |
| A v3 report (collections) · first | 2587 | 1 | 115.7 | 79.2 | 1047 | 1047 | 1720 /reports/v3/collections?page_size=500 |
| Universal · first | 15905 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 2865 | 3 | 30.0 | 82.2 | 3198 | 1484 | 1981 /home/bundle?period=month; 1589 /bookings/agreement-desk/list?counts_only=true; 511 /catalogues |
| Bookings · repeat | 2061 | 4 | 11.1 | 0.0 | 3383 | 1329 | 1421 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1382 /projects?page_size=100&with_total=false; 572 /notifications/unread-count |
| A booking · repeat | 393 | 1 | 0.8 | 0.0 | 158 | 158 | 201 /bookings/401/bundle |
| Customers · repeat | 1735 | 4 | 4.0 | 0.0 | 3164 | 1524 | 1541 /customers?page_size=24&sort=-created_at&card_segment=attent; 1128 /customers/segments; 429 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7012 | 3 | 4.4 | 0.0 | 8105 | 6592 | 6603 /universal/hub-figures; 1380 /reports/activity?from_date=2026-04-01&to_date=2026-11-26; 365 /reports/data-quality |
| A v3 report (collections) · repeat | 109 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 170 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 10681 | 7 | 147.9 | 0.0 | 3169 | 1479 | 7801 /reports/v3/collections?page_size=500; 7772 /reports/presets?report_key=collections; 1011 /home/bundle?period=month |
