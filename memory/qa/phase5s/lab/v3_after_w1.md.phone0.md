
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7731 | 2 | 1.8 | 1261.7 | 849 | 582 | 1628 /auth/login-options; 901 /health |
| Home (after sign-in) | 5367 | 9 | 162.7 | 30.2 | 10831 | 3661 | 3901 /home/bundle?period=month; 2903 /catalogues; 1800 /bookings/agreement-desk/list |
| Bookings · first | 1881 | 2 | 33.1 | 105.0 | 626 | 358 | 517 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 332 /projects?page_size=100&with_total=false |
| A booking · first | 7170 | 3 | 2.4 | 1198.0 | 896 | 309 | 438 /bookings/401; 434 /bookings/401/ledger; 380 /bookings/401/actions |
| Customers · first | 4987 | 4 | 10.1 | 25.8 | 10946 | 4432 | 4585 /customers?page_size=24&sort=-created_at&card_segment=attent; 3423 /customers/segments; 2882 /customers?page_size=1&with_total=true |
| Masters · first | 271 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6999 | 4 | 4.8 | 51.3 | 6339 | 6034 | 6454 /universal/hub-figures; 252 /notifications/unread-count; 216 /auth/me |
| A v3 report (collections) · first | 1971 | 1 | 115.8 | 79.2 | 654 | 654 | 1296 /reports/v3/collections?page_size=500 |
| Universal · first | 6500 | 1 | 0.7 | 0.0 | 148 | 148 | 5524 /reports/presets?report_key=collections |
| Home (again) · first | 8696 | 5 | 155.1 | 82.3 | 8127 | 4091 | 4275 /catalogues; 2317 /home/bundle?period=month; 1750 /bookings/agreement-desk/list |
| Bookings · repeat | 4141 | 4 | 34.7 | 0.0 | 5362 | 2109 | 2367 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1957 /projects?page_size=100&with_total=false; 803 /auth/me |
| A booking · repeat | 317 | 3 | 2.4 | 0.0 | 219 | 74 | 227 /bookings/401/ledger; 209 /bookings/401/actions; 153 /bookings/401 |
| Customers · repeat | 3269 | 4 | 4.0 | 0.0 | 7154 | 2864 | 3154 /customers?page_size=24&sort=-created_at&card_segment=attent; 2278 /customers/segments; 1903 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8167 | 2 | 3.0 | 0.0 | 9034 | 7666 | 7792 /reports/data-quality; 1509 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 63 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6928 | 2 | 116.3 | 0.0 | 390 | 320 | 5496 /reports/v3/collections?page_size=500; 5469 /reports/presets?report_key=collections |
| Home (again) · repeat | 9240 | 7 | 156.5 | 0.0 | 1101 | 410 | 1139 /bookings/agreement-desk/list; 777 /catalogues; 726 /home/bundle?period=month |
