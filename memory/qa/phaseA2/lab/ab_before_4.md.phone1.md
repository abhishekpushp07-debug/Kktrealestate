
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4882 | 2 | 1.8 | 809.5 | 149 | 76 | 693 /health; 196 /auth/login-options |
| Home (after sign-in) | 9186 | 7 | 59.3 | 501.0 | 15744 | 4398 | 4887 /home/bundle?period=month; 3668 /auth/login; 3369 /catalogues |
| Bookings · first | 1324 | 2 | 0.7 | 102.0 | 0 | 0 | 458 /projects?page_size=100&with_total=false; 455 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7910 | 3 | 10.7 | 1204.1 | 2619 | 1145 | 1900 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1887 /projects?page_size=100&with_total=false; 993 /bookings/401/bundle |
| Customers · first | 7100 | 4 | 10.1 | 26.3 | 13983 | 6444 | 6651 /customers?page_size=24&sort=-created_at&card_segment=attent; 3816 /customers/segments; 2952 /customers?page_size=1&with_total=true |
| Masters · first | 219 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3249 | 2 | 3.2 | 52.0 | 1165 | 605 | 915 /auth/me; 841 /notifications/unread-count |
| A v3 report (collections) · first | 3306 | 1 | 115.8 | 79.7 | 1895 | 1895 | 2675 /reports/v3/collections?page_size=500 |
| Universal · first | 5880 | 1 | 0.7 | 0.0 | 1482 | 1482 | 5066 /reports/presets?report_key=collections |
| Home (again) · first | 9211 | 4 | 52.1 | 0.0 | 8280 | 3932 | 4180 /catalogues; 3046 /home/bundle?period=month; 1668 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 3583 | 3 | 10.5 | 6.3 | 6324 | 2879 | 3056 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2865 /projects?page_size=100&with_total=false; 961 /notifications/unread-count |
| A booking · repeat | 393 | 1 | 0.8 | 0.0 | 255 | 255 | 312 /bookings/401/bundle |
| Customers · repeat | 1481 | 4 | 4.0 | 0.0 | 3242 | 1376 | 1386 /customers?page_size=24&sort=-created_at&card_segment=attent; 1250 /customers/segments; 638 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3690 | 3 | 4.3 | 0.0 | 6269 | 3290 | 3382 /reports/data-quality; 2020 /universal/hub-figures; 1249 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 32 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 25374 | 8 | 409.5 | 82.2 | 11578 | 5165 | 7874 /universal/run; 4806 /reports/v3/collections?page_size=500; 4096 /reports/presets?report_key=collections |
| Home (again) · repeat | 2075 | 2 | 29.6 | 0.0 | 1923 | 1290 | 1475 /home/bundle?period=month; 664 /bookings/agreement-desk/list?counts_only=true |
