
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4748 | 2 | 1.8 | 683.1 | 651 | 633 | 1349 /health; 244 /auth/login-options |
| Home (after sign-in) | 7300 | 9 | 59.9 | 500.9 | 6123 | 1833 | 2977 /auth/login; 1498 /home/bundle?period=month; 1157 /catalogues |
| Bookings · first | 2831 | 2 | 9.8 | 108.3 | 2316 | 1162 | 1852 /projects?page_size=100&with_total=false; 1438 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 8207 | 1 | 0.8 | 1204.1 | 733 | 733 | 1274 /bookings/401/bundle |
| Customers · first | 5896 | 4 | 10.0 | 26.3 | 11593 | 5201 | 5465 /customers?page_size=24&sort=-created_at&card_segment=attent; 3485 /customers/segments; 2901 /customers?page_size=1&with_total=true |
| Masters · first | 270 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 1932 | 2 | 3.1 | 52.0 | 1340 | 969 | 1107 /auth/me; 773 /notifications/unread-count |
| A v3 report (collections) · first | 2184 | 1 | 115.5 | 79.7 | 797 | 797 | 1502 /reports/v3/collections?page_size=500 |
| Universal · first | 6743 | 1 | 0.7 | 0.0 | 844 | 844 | 5845 /reports/presets?report_key=collections |
| Home (again) · first | 6254 | 3 | 30.2 | 82.2 | 3691 | 1906 | 2310 /home/bundle?period=month; 1282 /bookings/agreement-desk/list?counts_only=true; 909 /catalogues |
| Bookings · repeat | 2584 | 4 | 8.1 | 0.0 | 2479 | 1047 | 1693 /projects?page_size=100&with_total=false; 1638 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 889 /auth/me |
| A booking · repeat | 1011 | 1 | 0.8 | 0.0 | 369 | 369 | 915 /bookings/401/bundle |
| Customers · repeat | 5600 | 4 | 4.0 | 0.0 | 11431 | 5367 | 5483 /customers?page_size=24&sort=-created_at&card_segment=attent; 3142 /customers/segments; 2345 /customers?page_size=1&with_total=true |
| Masters · repeat | 53 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 9006 | 3 | 4.3 | 0.0 | 8003 | 6964 | 6986 /universal/hub-figures; 691 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 499 /reports/data-quality |
| A v3 report (collections) · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16124 | 8 | 409.8 | 0.0 | 1338 | 1177 | 3805 /reports/v3/collections?page_size=500; 3753 /reports/presets?report_key=collections; 2634 /universal/run |
| Home (again) · repeat | 925 | 2 | 29.3 | 0.0 | 293 | 205 | 326 /home/bundle?period=month; 242 /bookings/agreement-desk/list?counts_only=true |
