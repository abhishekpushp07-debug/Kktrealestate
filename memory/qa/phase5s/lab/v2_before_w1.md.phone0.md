
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7707 | 2 | 1.8 | 1261.9 | 801 | 799 | 1611 /auth/login-options; 284 /health |
| Home (after sign-in) | 7377 | 9 | 162.7 | 30.2 | 14317 | 4588 | 5308 /catalogues; 2694 /bookings/agreement-desk/list; 2488 /home/bundle?period=month |
| Bookings · first | 1741 | 2 | 32.9 | 105.0 | 294 | 175 | 426 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 231 /projects?page_size=100&with_total=false |
| A booking · first | 7026 | 3 | 2.3 | 1198.0 | 212 | 82 | 221 /bookings/401/actions; 212 /bookings/401/ledger; 187 /bookings/401 |
| Customers · first | 4977 | 4 | 10.1 | 25.8 | 8775 | 4367 | 4486 /customers?page_size=24&sort=-created_at&card_segment=attent; 2504 /customers/segments; 1642 /customers?page_size=1&with_total=true |
| Masters · first | 263 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5891 | 3 | 4.4 | 51.3 | 6004 | 5235 | 5336 /universal/hub-figures; 497 /notifications/unread-count; 485 /auth/me |
| A v3 report (collections) · first | 4070 | 1 | 115.9 | 79.2 | 2453 | 2453 | 3401 /reports/v3/collections?page_size=500 |
| Universal · first | 6486 | 1 | 0.7 | 0.0 | 26 | 26 | 5290 /reports/presets?report_key=collections |
| Home (again) · first | 6411 | 5 | 154.8 | 0.0 | 4042 | 1512 | 2523 /home/bundle?period=month; 1918 /catalogues; 1808 /bookings/agreement-desk/list |
| Bookings · repeat | 1356 | 3 | 33.5 | 0.0 | 940 | 468 | 676 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 567 /projects?page_size=100&with_total=false; 162 /auth/me |
| A booking · repeat | 1223 | 4 | 3.0 | 0.0 | 2836 | 802 | 1009 /notifications/unread-count; 999 /bookings/401/ledger; 992 /bookings/401/actions |
| Customers · repeat | 6386 | 4 | 4.0 | 0.0 | 13536 | 5819 | 6240 /customers?page_size=24&sort=-created_at&card_segment=attent; 3912 /customers/segments; 3603 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6973 | 3 | 4.4 | 0.0 | 13881 | 6860 | 6918 /universal/hub-figures; 5447 /reports/data-quality; 1991 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 111 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 7700 | 9 | 273.0 | 0.0 | 1568 | 529 | 5349 /reports/v3/collections?page_size=500; 5347 /reports/presets?report_key=collections; 1188 /bookings/agreement-desk/list |
