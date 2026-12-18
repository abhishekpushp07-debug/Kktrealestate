
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 8220 | 2 | 1.8 | 1306.8 | 1214 | 1140 | 1489 /health; 1358 /auth/login-options |
| Home (after sign-in) | 9617 | 9 | 972.8 | 30.2 | 9678 | 5713 | 7182 /home/bundle?period=month; 5406 /bookings/agreement-desk/list; 1590 /auth/login |
| Bookings · first | 3893 | 2 | 199.0 | 105.0 | 2426 | 1241 | 2257 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1400 /projects?page_size=100&with_total=false |
| A booking · first | 7299 | 3 | 2.4 | 1198.0 | 102 | 88 | 411 /bookings/401/ledger; 247 /bookings/401/actions; 123 /bookings/401 |
| Customers · first | 2853 | 4 | 49.7 | 25.8 | 4661 | 1888 | 2261 /customers?page_size=24&sort=-created_at&card_segment=attent; 1541 /customers/segments; 1324 /customers?page_size=1&with_total=true |
| Masters · first | 300 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7879 | 3 | 9.8 | 51.3 | 7442 | 6934 | 7181 /universal/hub-figures; 402 /auth/me; 318 /notifications/unread-count |
| A v3 report (collections) · first | 4301 | 1 | 567.6 | 79.2 | 507 | 507 | 3575 /reports/v3/collections?page_size=500 |
| Universal · first | 10086 | 1 | 0.7 | 0.0 | 165 | 165 | 8069 /reports/presets?report_key=collections |
| Home (again) · first | 11791 | 7 | 890.4 | 81.4 | 12547 | 4914 | 7509 /bookings/agreement-desk/list; 6782 /home/bundle?period=month; 2116 /catalogues |
| Bookings · repeat | 1310 | 2 | 20.8 | 0.0 | 896 | 602 | 718 /projects?page_size=100&with_total=false; 679 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 319 | 3 | 2.4 | 0.0 | 56 | 24 | 220 /bookings/401/actions; 209 /bookings/401/ledger; 185 /bookings/401 |
| Customers · repeat | 3287 | 4 | 4.9 | 0.0 | 7839 | 3019 | 3112 /customers?page_size=24&sort=-created_at&card_segment=attent; 2602 /customers/segments; 2092 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8599 | 2 | 2.0 | 0.0 | 3621 | 3517 | 3611 /universal/hub-figures; 187 /auth/me |
| A v3 report (collections) · repeat | 802 | 1 | 0.7 | 0.0 | 149 | 149 | 220 /notifications/unread-count |
| Universal · repeat | 28664 | 7 | 578.6 | 0.0 | 1936 | 1167 | 7302 /reports/v3/collections?page_size=500; 7213 /reports/presets?report_key=collections; 301 /universal/views |
| Home (again) · repeat | 15936 | 0 | 0.0 | 0.0 | 0 | 0 |  |
