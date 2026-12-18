
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4883 | 2 | 1.8 | 809.5 | 498 | 455 | 764 /health; 229 /auth/login-options |
| Home (after sign-in) | 9028 | 7 | 59.3 | 500.8 | 14872 | 4289 | 4747 /catalogues; 3444 /auth/login; 3253 /home/bundle?period=month |
| Bookings · first | 2541 | 2 | 9.8 | 108.3 | 1768 | 936 | 1081 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1004 /projects?page_size=100&with_total=false |
| A booking · first | 9082 | 1 | 0.8 | 1204.1 | 1304 | 1304 | 2093 /bookings/401/bundle |
| Customers · first | 5871 | 4 | 10.1 | 26.3 | 11282 | 5310 | 5397 /customers?page_size=24&sort=-created_at&card_segment=attent; 3320 /customers/segments; 2196 /customers?page_size=1&with_total=true |
| Masters · first | 2709 | 2 | 3.1 | 5.5 | 545 | 317 | 387 /notifications/unread-count; 381 /auth/me |
| Reports · first | 7355 | 1 | 1.3 | 52.0 | 6476 | 6476 | 6764 /universal/hub-figures |
| A v3 report (collections) · first | 2853 | 1 | 116.1 | 79.7 | 1411 | 1411 | 2167 /reports/v3/collections?page_size=500 |
| Universal · first | 5520 | 1 | 0.7 | 0.0 | 82 | 82 | 4647 /reports/presets?report_key=collections |
| Home (again) · first | 2326 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 4256 | 6 | 10.9 | 0.0 | 5815 | 1983 | 2113 /projects?page_size=100&with_total=false; 2079 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1510 /catalogues |
| A booking · repeat | 1253 | 1 | 0.8 | 0.0 | 990 | 990 | 1135 /bookings/401/bundle |
| Customers · repeat | 6519 | 4 | 4.0 | 0.0 | 15477 | 5709 | 6427 /customers?page_size=24&sort=-created_at&card_segment=attent; 4743 /customers/segments; 4716 /customers?page_size=1&with_total=true |
| Masters · repeat | 58 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4903 | 1 | 1.3 | 0.0 | 4771 | 4771 | 4805 /universal/hub-figures |
| A v3 report (collections) · repeat | 99 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 21228 | 8 | 390.1 | 82.2 | 12285 | 6273 | 7864 /universal/run; 4392 /reports/v3/collections?page_size=500; 4295 /reports/presets?report_key=collections |
| Home (again) · repeat | 3824 | 2 | 29.4 | 0.0 | 4071 | 2851 | 3217 /home/bundle?period=month; 1353 /bookings/agreement-desk/list?counts_only=true |
