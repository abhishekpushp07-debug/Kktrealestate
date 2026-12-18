
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4936 | 2 | 1.8 | 809.4 | 336 | 247 | 605 /auth/login-options; 281 /health |
| Home (after sign-in) | 12103 | 6 | 30.4 | 500.7 | 10863 | 3974 | 4407 /catalogues; 2793 /auth/login; 2141 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2585 | 2 | 9.9 | 108.3 | 1997 | 1006 | 1502 /projects?page_size=100&with_total=false; 1150 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7196 | 1 | 0.8 | 1204.1 | 249 | 249 | 303 /bookings/401/bundle |
| Customers · first | 8507 | 6 | 13.2 | 26.3 | 11443 | 4408 | 4663 /customers?page_size=24&sort=-created_at&card_segment=attent; 3310 /customers/segments; 3056 /customers?page_size=1&with_total=true |
| Masters · first | 280 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 837 | 2 | 0.7 | 52.0 | 0 | 0 | 254 /universal/hub-figures; 247 /reports/v3 |
| A v3 report (collections) · first | 9918 | 2 | 116.9 | 79.7 | 1614 | 1523 | 4847 /reports/presets?report_key=collections; 2297 /reports/v3/collections?page_size=500 |
| Universal · first | 14778 | 5 | 5.8 | 82.2 | 6812 | 2098 | 2250 /universal/meta; 1675 /notifications/unread-count; 1547 /universal/views |
| Home (again) · first | 5165 | 2 | 29.5 | 0.0 | 4955 | 4029 | 4498 /home/bundle?period=month; 1240 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2046 | 2 | 9.9 | 0.0 | 2788 | 1524 | 1623 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1593 /projects?page_size=100&with_total=false |
| A booking · repeat | 442 | 1 | 0.8 | 0.0 | 134 | 134 | 375 /bookings/401/bundle |
| Customers · repeat | 3304 | 4 | 9.3 | 0.0 | 7118 | 3065 | 3174 /customers?page_size=24&sort=-created_at&card_segment=attent; 1930 /customers/segments; 1705 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 5927 | 4 | 5.0 | 0.0 | 8473 | 5284 | 5376 /universal/hub-figures; 2096 /reports/data-quality; 807 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 15661 | 2 | 116.9 | 0.0 | 1585 | 1447 | 4252 /reports/v3/collections?page_size=500; 4182 /reports/presets?report_key=collections |
| Home (again) · repeat | 5067 | 6 | 298.9 | 0.0 | 9144 | 4321 | 4553 /home/bundle?period=month; 4328 /universal/run; 740 /bookings/agreement-desk/list?counts_only=true |
