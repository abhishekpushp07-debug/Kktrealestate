
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7716 | 2 | 1.8 | 1261.8 | 370 | 286 | 1510 /auth/login-options; 589 /health |
| Home (after sign-in) | 7590 | 9 | 162.7 | 30.2 | 18209 | 4022 | 4974 /catalogues; 4409 /home/bundle?period=month; 4255 /bookings/agreement-desk/list |
| Bookings · first | 2424 | 2 | 33.3 | 105.0 | 1004 | 768 | 1078 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 473 /projects?page_size=100&with_total=false |
| A booking · first | 7009 | 3 | 2.4 | 1198.0 | 374 | 186 | 299 /bookings/401/ledger; 203 /bookings/401/actions; 199 /bookings/401 |
| Customers · first | 625 | 4 | 2.4 | 25.8 | 76 | 76 | 204 /customers/rm-options; 195 /customers?page_size=24&sort=-created_at&card_segment=attent; 187 /customers/segments |
| Masters · first | 5372 | 3 | 8.7 | 5.5 | 11098 | 4471 | 4876 /customers?page_size=24&sort=-created_at&card_segment=attent; 3946 /customers/segments; 3419 /customers?page_size=1&with_total=true |
| Reports · first | 7538 | 4 | 4.8 | 51.3 | 7881 | 6970 | 7010 /universal/hub-figures; 558 /auth/me; 548 /notifications/unread-count |
| A v3 report (collections) · first | 4389 | 1 | 115.8 | 79.2 | 2908 | 2908 | 3772 /reports/v3/collections?page_size=500 |
| Universal · first | 5997 | 1 | 0.3 | 0.0 | 0 | 0 | 5296 /reports/presets?report_key=collections |
| Home (again) · first | 13825 | 9 | 157.1 | 82.3 | 16606 | 3665 | 5249 /home/bundle?period=month; 4181 /bookings/agreement-desk/list; 3848 /home/bundle?period=month |
| Bookings · repeat | 1165 | 2 | 6.8 | 0.0 | 1146 | 578 | 693 /projects?page_size=100&with_total=false; 607 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 782 | 3 | 2.4 | 0.0 | 1086 | 479 | 677 /bookings/401/actions; 606 /bookings/401/ledger; 589 /bookings/401 |
| Customers · repeat | 6091 | 4 | 4.0 | 0.0 | 13694 | 5854 | 5999 /customers?page_size=24&sort=-created_at&card_segment=attent; 3597 /customers/segments; 3065 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4941 | 4 | 8.2 | 0.0 | 7071 | 4269 | 4292 /reports/v3; 2306 /universal/hub-figures; 528 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 37 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4496 | 2 | 116.3 | 0.0 | 147 | 86 | 3591 /reports/v3/collections?page_size=500; 3517 /reports/presets?report_key=collections |
| Home (again) · repeat | 7602 | 7 | 135.3 | 0.0 | 458 | 273 | 5569 /auth/me; 901 /bookings/agreement-desk/list; 507 /notifications/unread-count |
