
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7729 | 2 | 1.8 | 1262.0 | 433 | 346 | 1571 /auth/login-options; 678 /health |
| Home (after sign-in) | 10208 | 15 | 165.0 | 30.2 | 12960 | 3913 | 4152 /home/bundle?period=month; 2551 /bootstrap; 2215 /auth/login |
| Bookings · first | 2804 | 2 | 33.3 | 105.0 | 2032 | 1114 | 1364 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1239 /projects?page_size=100&with_total=false |
| A booking · first | 8922 | 3 | 2.4 | 1198.0 | 5365 | 2035 | 2194 /bookings/401/actions; 2188 /bookings/401; 2122 /bookings/401/ledger |
| Customers · first | 3325 | 4 | 10.1 | 25.8 | 5874 | 2784 | 2879 /customers?page_size=24&sort=-created_at&card_segment=attent; 1394 /customers?page_size=1&with_total=true; 1299 /customers/segments |
| Masters · first | 1228 | 1 | 0.3 | 5.5 | 0 | 0 | 225 /auth/me |
| Reports · first | 759 | 3 | 1.0 | 51.3 | 0 | 0 | 188 /universal/hub-figures; 160 /reports/v3; 160 /auth/me |
| A v3 report (collections) · first | 10723 | 3 | 117.2 | 79.2 | 3829 | 1647 | 5375 /reports/presets?report_key=collections; 2390 /reports/v3/collections?page_size=500; 791 /notifications/unread-count |
| Universal · first | 14511 | 5 | 294.2 | 82.3 | 8444 | 4974 | 6795 /universal/run; 2172 /catalogues; 1587 /universal/meta |
| Home (again) · first | 5305 | 9 | 135.4 | 0.0 | 3827 | 1997 | 2104 /project-loans/reminders/home; 1563 /bookings/agreement-desk/list; 1496 /home/bundle?period=month |
| Bookings · repeat | 2192 | 2 | 6.8 | 0.0 | 3060 | 1656 | 1716 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1500 /projects?page_size=100&with_total=false |
| A booking · repeat | 662 | 3 | 1.0 | 0.0 | 0 | 0 | 578 /bookings/401/actions; 565 /bookings/401/ledger; 408 /bookings/401 |
| Customers · repeat | 4308 | 7 | 5.0 | 0.0 | 9251 | 4013 | 4215 /customers?page_size=24&sort=-created_at&card_segment=attent; 2894 /customers/segments; 2324 /customers?page_size=1&with_total=true |
| Masters · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3797 | 4 | 8.2 | 0.0 | 5033 | 3185 | 3209 /reports/v3; 1327 /universal/hub-figures; 482 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 31 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4567 | 2 | 116.3 | 0.0 | 291 | 286 | 3846 /reports/v3/collections?page_size=500; 3786 /reports/presets?report_key=collections |
| Home (again) · repeat | 7415 | 7 | 137.1 | 0.0 | 667 | 286 | 5113 /auth/me; 1031 /bookings/agreement-desk/list; 615 /home/bundle?period=month |
