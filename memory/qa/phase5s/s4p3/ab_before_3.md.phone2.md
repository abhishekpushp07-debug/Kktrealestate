
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6390 | 2 | 1.8 | 989.0 | 447 | 378 | 1115 /auth/login-options; 707 /health |
| Home (after sign-in) | 7712 | 7 | 59.2 | 307.5 | 12815 | 4894 | 5298 /home/bundle?period=month; 2692 /catalogues; 2208 /bootstrap |
| Bookings · first | 2455 | 2 | 9.9 | 107.8 | 1745 | 926 | 1050 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1036 /projects?page_size=100&with_total=false |
| A booking · first | 7543 | 1 | 0.8 | 1203.9 | 473 | 473 | 641 /bookings/401/bundle |
| Customers · first | 2004 | 4 | 10.1 | 25.8 | 3632 | 1410 | 1490 /customers?page_size=24&sort=-created_at&card_segment=attent; 1287 /customers/segments; 895 /customers?page_size=1&with_total=true |
| Masters · first | 239 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8257 | 3 | 4.5 | 51.3 | 8300 | 7496 | 7692 /universal/hub-figures; 544 /notifications/unread-count; 372 /auth/me |
| A v3 report (collections) · first | 3667 | 1 | 115.5 | 79.2 | 2153 | 2153 | 2973 /reports/v3/collections?page_size=500 |
| Universal · first | 6723 | 1 | 0.7 | 0.0 | 422 | 422 | 5884 /reports/presets?report_key=collections |
| Home (again) · first | 12901 | 5 | 31.1 | 82.2 | 7915 | 5613 | 5908 /home/bundle?period=month; 1100 /bookings/agreement-desk/list?counts_only=true; 902 /catalogues |
| Bookings · repeat | 1778 | 3 | 7.5 | 0.0 | 2469 | 1117 | 1291 /projects?page_size=100&with_total=false; 1233 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 760 /notifications/unread-count |
| A booking · repeat | 273 | 1 | 0.8 | 0.0 | 57 | 57 | 160 /bookings/401/bundle |
| Customers · repeat | 4802 | 4 | 4.0 | 0.0 | 11658 | 4441 | 4675 /customers?page_size=24&sort=-created_at&card_segment=attent; 3730 /customers/segments; 3389 /customers?page_size=1&with_total=true |
| Masters · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 14603 | 3 | 2.8 | 0.0 | 11917 | 6208 | 6246 /universal/hub-figures; 5115 /reports/v3; 985 /auth/me |
| A v3 report (collections) · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 10201 | 3 | 116.9 | 0.0 | 5511 | 4094 | 5747 /reports/v3/collections?page_size=500; 4724 /reports/presets?report_key=collections; 4213 /notifications/unread-count |
| Home (again) · repeat | 9700 | 6 | 56.0 | 0.0 | 13342 | 6454 | 6873 /home/bundle?period=month; 4274 /catalogues; 1625 /bookings/agreement-desk/list?counts_only=true |
