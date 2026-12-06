
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7291 | 2 | 1.8 | 1156.5 | 416 | 324 | 1273 /auth/login-options; 740 /health |
| Home (after sign-in) | 11554 | 8 | 712.3 | 30.8 | 14950 | 3222 | 6615 /bookings/agreement-desk/list; 5532 /catalogues; 3160 /bootstrap |
| Bookings · first | 4685 | 2 | 201.4 | 105.0 | 2765 | 1930 | 3360 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1001 /projects?page_size=100&with_total=false |
| A booking · first | 7305 | 3 | 2.4 | 1198.0 | 237 | 80 | 211 /bookings/401; 192 /bookings/401/ledger; 185 /bookings/401/actions |
| Customers · first | 6999 | 6 | 58.3 | 25.8 | 11685 | 4154 | 4683 /customers?page_size=24&sort=-created_at&card_segment=attent; 2986 /customers/segments; 2978 /customers?page_size=1&with_total=true |
| Masters · first | 224 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 466 | 0 | 0.0 | 51.3 | 0 | 0 |  |
| A v3 report (collections) · first | 12995 | 2 | 421.5 | 79.2 | 2570 | 2358 | 6584 /reports/presets?report_key=collections; 4893 /reports/v3/collections?page_size=500 |
| Universal · first | 3013 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 8237 | 7 | 752.6 | 81.4 | 9197 | 6181 | 7027 /home/bundle?period=month; 4804 /bookings/agreement-desk/list; 867 /catalogues |
| Bookings · repeat | 2469 | 2 | 201.4 | 0.0 | 2169 | 1165 | 2201 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1138 /projects?page_size=100&with_total=false |
| A booking · repeat | 1237 | 3 | 2.5 | 0.0 | 2039 | 777 | 1115 /bookings/401/ledger; 1096 /bookings/401; 1008 /bookings/401/actions |
| Customers · repeat | 3361 | 4 | 4.9 | 0.0 | 8263 | 3128 | 3270 /customers?page_size=24&sort=-created_at&card_segment=attent; 2572 /customers/segments; 2271 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8923 | 2 | 1.3 | 0.0 | 1477 | 893 | 1184 /auth/me; 698 /notifications/unread-count |
| A v3 report (collections) · repeat | 5911 | 2 | 421.4 | 0.0 | 1556 | 1157 | 5219 /reports/v3/collections?page_size=500; 5202 /reports/presets?report_key=collections |
| Universal · repeat | 14805 | 4 | 7.5 | 0.0 | 55 | 33 | 236 /catalogues; 191 /auth/me; 184 /universal/meta |
| Home (again) · repeat | 8438 | 1 | 0.7 | 0.0 | 10 | 10 | 377 /notifications/unread-count |
