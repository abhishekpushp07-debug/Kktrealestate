
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4801 | 2 | 1.8 | 809.4 | 475 | 268 | 394 /health; 333 /auth/login-options |
| Home (after sign-in) | 10906 | 7 | 59.1 | 500.9 | 17757 | 5830 | 6659 /catalogues; 3687 /home/bundle?period=month; 3606 /auth/login |
| Bookings · first | 2509 | 2 | 9.8 | 108.3 | 1332 | 756 | 1169 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 825 /projects?page_size=100&with_total=false |
| A booking · first | 8410 | 1 | 0.8 | 1204.1 | 1002 | 1002 | 1579 /bookings/401/bundle |
| Customers · first | 8975 | 6 | 13.2 | 26.3 | 15703 | 5682 | 5919 /customers?page_size=24&sort=-created_at&card_segment=attent; 4601 /customers/segments; 4553 /customers?page_size=1&with_total=true |
| Masters · first | 226 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8274 | 1 | 1.3 | 52.0 | 7651 | 7651 | 7747 /universal/hub-figures |
| A v3 report (collections) · first | 3297 | 1 | 115.6 | 79.7 | 1353 | 1353 | 2682 /reports/v3/collections?page_size=500 |
| Universal · first | 8304 | 1 | 0.7 | 0.0 | 39 | 39 | 4805 /reports/presets?report_key=collections |
| Home (again) · first | 6662 | 5 | 31.5 | 82.2 | 9266 | 4574 | 5020 /home/bundle?period=month; 2351 /bookings/agreement-desk/list?counts_only=true; 1293 /auth/me |
| Bookings · repeat | 1474 | 2 | 6.8 | 0.0 | 1898 | 950 | 1037 /projects?page_size=100&with_total=false; 1007 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 282 | 1 | 0.8 | 0.0 | 5 | 5 | 200 /bookings/401/bundle |
| Customers · repeat | 4789 | 4 | 4.0 | 0.0 | 9336 | 4610 | 4685 /customers?page_size=24&sort=-created_at&card_segment=attent; 3559 /customers/segments; 1490 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 10714 | 3 | 3.7 | 0.0 | 10034 | 7290 | 7814 /reports/data-quality; 2094 /reports/activity?from_date=2026-04-01&to_date=2026-11-28; 1221 /auth/me |
| A v3 report (collections) · repeat | 7000 | 3 | 116.9 | 0.0 | 2248 | 1589 | 6235 /notifications/unread-count; 4075 /reports/v3/collections?page_size=500; 4022 /reports/presets?report_key=collections |
| Universal · repeat | 8329 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 5832 | 7 | 31.6 | 0.0 | 5989 | 4400 | 4742 /home/bundle?period=month; 1323 /bookings/agreement-desk/list?counts_only=true; 628 /catalogues |
