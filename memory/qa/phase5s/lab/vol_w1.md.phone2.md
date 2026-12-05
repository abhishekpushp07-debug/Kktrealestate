
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 8137 | 2 | 1.8 | 1306.6 | 623 | 425 | 1855 /auth/login-options; 302 /health |
| Home (after sign-in) | 10518 | 8 | 844.0 | 30.2 | 12988 | 4290 | 6523 /bookings/agreement-desk/list; 6221 /catalogues; 2346 /bootstrap |
| Bookings · first | 3993 | 2 | 199.0 | 105.0 | 2658 | 1332 | 2588 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1772 /projects?page_size=100&with_total=false |
| A booking · first | 7472 | 3 | 2.5 | 1198.0 | 1403 | 485 | 684 /bookings/401/actions; 681 /bookings/401/ledger; 675 /bookings/401 |
| Customers · first | 5286 | 5 | 57.5 | 25.8 | 7552 | 2921 | 3485 /customers?page_size=24&sort=-created_at&card_segment=attent; 2579 /customers/segments; 2452 /customers?page_size=1&with_total=true |
| Masters · first | 1062 | 1 | 0.7 | 5.5 | 197 | 197 | 362 /notifications/unread-count |
| Reports · first | 467 | 0 | 0.0 | 51.3 | 0 | 0 |  |
| A v3 report (collections) · first | 5241 | 1 | 567.6 | 79.2 | 1585 | 1585 | 4616 /reports/v3/collections?page_size=500 |
| Universal · first | 9924 | 1 | 0.7 | 0.0 | 1001 | 1001 | 5449 /reports/presets?report_key=collections |
| Home (again) · first | 7438 | 7 | 890.7 | 81.4 | 10358 | 3855 | 6596 /bookings/agreement-desk/list; 5791 /home/bundle?period=month; 1666 /catalogues |
| Bookings · repeat | 1852 | 2 | 20.8 | 0.0 | 2354 | 1180 | 1444 /projects?page_size=100&with_total=false; 1389 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 581 | 3 | 2.5 | 0.0 | 734 | 254 | 471 /bookings/401; 452 /bookings/401/ledger; 405 /bookings/401/actions |
| Customers · repeat | 6603 | 4 | 4.9 | 0.0 | 12299 | 6139 | 6489 /customers?page_size=24&sort=-created_at&card_segment=attent; 3081 /customers/segments; 3029 /customers?page_size=1&with_total=true |
| Masters · repeat | 54 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8716 | 3 | 4.9 | 0.0 | 4418 | 2142 | 2633 /reports/activity?from_date=2026-04-01&to_date=2026-11-24; 1580 /auth/me; 1273 /notifications/unread-count |
| A v3 report (collections) · repeat | 98 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 10365 | 2 | 568.2 | 0.0 | 3013 | 2015 | 7837 /reports/v3/collections?page_size=500; 4600 /reports/presets?report_key=collections |
| Home (again) · repeat | 9844 | 8 | 898.4 | 0.0 | 571 | 256 | 4825 /bookings/agreement-desk/list; 1589 /home/bundle?period=month; 285 /reports/presets |
