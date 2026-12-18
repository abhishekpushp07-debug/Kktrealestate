
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6931 | 2 | 1.8 | 989.0 | 1156 | 946 | 1922 /auth/login-options; 541 /health |
| Home (after sign-in) | 9608 | 9 | 60.1 | 181.3 | 25052 | 7090 | 7284 /home/bundle?period=month; 5891 /catalogues; 5872 /bootstrap |
| Bookings · first | 3134 | 2 | 9.8 | 107.8 | 2401 | 1289 | 1434 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1291 /projects?page_size=100&with_total=false |
| A booking · first | 7185 | 1 | 0.8 | 1203.9 | 132 | 132 | 232 /bookings/401/bundle |
| Customers · first | 5621 | 4 | 10.1 | 25.8 | 12314 | 4959 | 5142 /customers?page_size=24&sort=-created_at&card_segment=attent; 3746 /customers/segments; 3403 /customers?page_size=1&with_total=true |
| Masters · first | 300 | 1 | 0.3 | 5.5 | 0 | 0 | 164 /auth/me |
| Reports · first | 8561 | 4 | 4.8 | 51.3 | 8671 | 7891 | 7995 /universal/hub-figures; 498 /notifications/unread-count; 478 /auth/me |
| A v3 report (collections) · first | 3228 | 1 | 116.0 | 79.2 | 1814 | 1814 | 2565 /reports/v3/collections?page_size=500 |
| Universal · first | 10462 | 1 | 0.7 | 0.0 | 796 | 796 | 5865 /reports/presets?report_key=collections |
| Home (again) · first | 5185 | 4 | 31.0 | 82.2 | 7611 | 4248 | 4612 /home/bundle?period=month; 1704 /bookings/agreement-desk/list?counts_only=true; 1236 /catalogues |
| Bookings · repeat | 2556 | 2 | 6.8 | 0.0 | 3004 | 1691 | 1987 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1582 /projects?page_size=100&with_total=false |
| A booking · repeat | 875 | 2 | 1.5 | 0.0 | 784 | 395 | 763 /bookings/401/bundle; 752 /notifications/unread-count |
| Customers · repeat | 5817 | 4 | 4.0 | 0.0 | 14721 | 5460 | 5706 /customers?page_size=24&sort=-created_at&card_segment=attent; 4191 /customers/segments; 4138 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 11312 | 4 | 5.0 | 0.0 | 12032 | 6721 | 7097 /universal/hub-figures; 3257 /reports/data-quality; 2042 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 99 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 8072 | 5 | 5.3 | 0.0 | 4692 | 1917 | 5381 /universal/run; 2216 /universal/meta; 1523 /catalogues |
| Home (again) · repeat | 460 | 2 | 0.7 | 0.0 | 0 | 0 | 188 /home/bundle?period=month; 181 /bookings/agreement-desk/list?counts_only=true |
