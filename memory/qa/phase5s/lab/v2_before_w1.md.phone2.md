
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7708 | 2 | 1.8 | 1261.9 | 980 | 853 | 1719 /auth/login-options; 299 /health |
| Home (after sign-in) | 7364 | 9 | 162.7 | 30.2 | 13899 | 4571 | 5303 /catalogues; 2686 /bookings/agreement-desk/list; 2609 /bootstrap |
| Bookings · first | 1733 | 2 | 32.9 | 105.0 | 288 | 177 | 402 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 196 /projects?page_size=100&with_total=false |
| A booking · first | 7072 | 3 | 2.3 | 1198.0 | 229 | 83 | 255 /bookings/401; 206 /bookings/401/actions; 189 /bookings/401/ledger |
| Customers · first | 5100 | 4 | 10.1 | 25.8 | 8990 | 4202 | 4585 /customers?page_size=24&sort=-created_at&card_segment=attent; 2515 /customers/segments; 2335 /customers?page_size=1&with_total=true |
| Masters · first | 221 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6527 | 3 | 4.4 | 51.3 | 6739 | 5924 | 5963 /universal/hub-figures; 586 /notifications/unread-count; 484 /auth/me |
| A v3 report (collections) · first | 3904 | 1 | 115.9 | 79.2 | 2407 | 2407 | 3280 /reports/v3/collections?page_size=500 |
| Universal · first | 19725 | 7 | 294.6 | 82.3 | 4056 | 1678 | 5486 /reports/presets?report_key=collections; 3294 /universal/run; 1171 /universal/meta |
| Home (again) · first | 2910 | 3 | 104.4 | 0.0 | 2670 | 1529 | 2627 /bookings/agreement-desk/list; 787 /project-loans/reminders/home; 780 /reports/presets |
| Bookings · repeat | 3298 | 2 | 33.1 | 0.0 | 4221 | 2158 | 2772 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2512 /projects?page_size=100&with_total=false |
| A booking · repeat | 696 | 3 | 2.4 | 0.0 | 1127 | 384 | 558 /bookings/401/actions; 468 /bookings/401; 463 /bookings/401/ledger |
| Customers · repeat | 791 | 4 | 4.0 | 0.0 | 1300 | 648 | 682 /customers?page_size=24&sort=-created_at&card_segment=attent; 590 /customers/segments; 191 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2102 | 3 | 4.3 | 0.0 | 2608 | 1689 | 1701 /universal/hub-figures; 509 /reports/activity?from_date=2026-04-01&to_date=2026-11-24; 487 /reports/data-quality |
| A v3 report (collections) · repeat | 31 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 15306 | 8 | 408.2 | 0.0 | 724 | 605 | 7310 /auth/me; 3902 /reports/v3/collections?page_size=500; 3862 /reports/presets?report_key=collections |
| Home (again) · repeat | 1084 | 4 | 133.5 | 0.0 | 300 | 184 | 871 /bookings/agreement-desk/list; 440 /home/bundle?period=month; 161 /reports/presets |
