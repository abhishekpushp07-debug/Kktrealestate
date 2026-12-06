
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7948 | 2 | 1.8 | 1262.0 | 707 | 608 | 1898 /auth/login-options; 754 /health |
| Home (after sign-in) | 8442 | 13 | 164.6 | 30.2 | 13064 | 5621 | 6068 /home/bundle?period=month; 2334 /catalogues; 1980 /bootstrap |
| Bookings · first | 2968 | 2 | 33.2 | 105.0 | 2106 | 1155 | 1647 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1443 /projects?page_size=100&with_total=false |
| A booking · first | 7016 | 3 | 2.3 | 1198.0 | 289 | 99 | 219 /bookings/401/actions; 207 /bookings/401; 187 /bookings/401/ledger |
| Customers · first | 5889 | 4 | 10.1 | 25.8 | 10601 | 5307 | 5407 /customers?page_size=24&sort=-created_at&card_segment=attent; 3395 /customers/segments; 1956 /customers?page_size=1&with_total=true |
| Masters · first | 985 | 1 | 2.5 | 5.5 | 630 | 630 | 780 /auth/me |
| Reports · first | 6352 | 2 | 1.5 | 51.3 | 6319 | 5759 | 5829 /reports/v3; 762 /notifications/unread-count |
| A v3 report (collections) · first | 3799 | 1 | 115.7 | 79.2 | 2292 | 2292 | 3109 /reports/v3/collections?page_size=500 |
| Universal · first | 6691 | 1 | 0.7 | 0.0 | 574 | 574 | 5870 /reports/presets?report_key=collections |
| Home (again) · first | 4978 | 7 | 2.4 | 82.3 | 0 | 0 | 363 /auth/me; 351 /notifications/unread-count; 306 /home/bundle?period=month |
| Bookings · repeat | 7755 | 9 | 162.6 | 0.0 | 12335 | 4982 | 7242 /home/bundle?period=month; 5200 /catalogues; 2884 /bookings/agreement-desk/list |
| A booking · repeat | 1895 | 3 | 2.4 | 0.0 | 4523 | 1539 | 1774 /bookings/401/actions; 1753 /bookings/401; 1747 /bookings/401/ledger |
| Customers · repeat | 5039 | 4 | 4.0 | 0.0 | 8610 | 4496 | 4937 /customers?page_size=24&sort=-created_at&card_segment=attent; 2626 /customers/segments; 2092 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4565 | 2 | 2.8 | 0.0 | 1847 | 1847 | 2082 /auth/me; 187 /auth/me |
| A v3 report (collections) · repeat | 8341 | 3 | 117.1 | 0.0 | 6408 | 3476 | 7236 /notifications/unread-count; 4523 /reports/v3/collections?page_size=500; 4468 /reports/presets?report_key=collections |
| Universal · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 4453 | 8 | 159.7 | 0.0 | 604 | 255 | 989 /bookings/agreement-desk/list; 585 /home/bundle?period=month; 328 /catalogues |
