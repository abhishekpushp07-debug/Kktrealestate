
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7723 | 2 | 1.8 | 1261.7 | 501 | 490 | 1889 /auth/login-options; 296 /health |
| Home (after sign-in) | 8814 | 9 | 163.0 | 30.2 | 17166 | 6310 | 6625 /home/bundle?period=month; 4983 /catalogues; 2184 /bookings/agreement-desk/list |
| Bookings · first | 1928 | 2 | 32.9 | 105.0 | 840 | 423 | 632 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 496 /projects?page_size=100&with_total=false |
| A booking · first | 7074 | 3 | 2.4 | 1198.0 | 625 | 254 | 375 /bookings/401; 373 /bookings/401/ledger; 302 /bookings/401/actions |
| Customers · first | 4915 | 4 | 10.1 | 25.8 | 9916 | 3993 | 4449 /customers?page_size=24&sort=-created_at&card_segment=attent; 2769 /customers/segments; 2642 /customers?page_size=1&with_total=true |
| Masters · first | 251 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6411 | 3 | 4.4 | 51.3 | 6303 | 5754 | 5900 /universal/hub-figures; 470 /auth/me; 466 /notifications/unread-count |
| A v3 report (collections) · first | 3521 | 1 | 115.9 | 79.2 | 1906 | 1906 | 2830 /reports/v3/collections?page_size=500 |
| Universal · first | 6490 | 1 | 0.7 | 0.0 | 319 | 319 | 5391 /reports/presets?report_key=collections |
| Home (again) · first | 5504 | 5 | 154.8 | 0.0 | 1475 | 630 | 1222 /bookings/agreement-desk/list; 1137 /home/bundle?period=month; 400 /catalogues |
| Bookings · repeat | 1834 | 3 | 33.6 | 0.0 | 1029 | 498 | 522 /auth/me; 480 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 360 /projects?page_size=100&with_total=false |
| A booking · repeat | 753 | 4 | 3.0 | 0.0 | 1760 | 455 | 679 /bookings/401/ledger; 612 /bookings/401; 606 /bookings/401/actions |
| Customers · repeat | 6141 | 4 | 4.0 | 0.0 | 13293 | 5634 | 6025 /customers?page_size=24&sort=-created_at&card_segment=attent; 3768 /customers/segments; 3698 /customers?page_size=1&with_total=true |
| Masters · repeat | 73 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6921 | 3 | 4.4 | 0.0 | 13716 | 6809 | 6835 /universal/hub-figures; 5327 /reports/data-quality; 1944 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 99 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 17492 | 8 | 410.7 | 82.3 | 1104 | 656 | 5021 /reports/v3/collections?page_size=500; 4931 /reports/presets?report_key=collections; 2090 /universal/run |
| Home (again) · repeat | 1127 | 4 | 133.5 | 0.0 | 377 | 229 | 873 /bookings/agreement-desk/list; 397 /home/bundle?period=month; 164 /reports/presets |
