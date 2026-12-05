
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7300 | 2 | 1.8 | 1156.5 | 529 | 407 | 1270 /auth/login-options; 698 /health |
| Home (after sign-in) | 11412 | 8 | 712.3 | 30.8 | 15084 | 3607 | 6617 /bookings/agreement-desk/list; 5533 /catalogues; 3173 /bootstrap |
| Bookings · first | 5100 | 2 | 201.4 | 105.0 | 3673 | 2578 | 3761 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1306 /projects?page_size=100&with_total=false |
| A booking · first | 7527 | 3 | 2.5 | 1198.0 | 591 | 202 | 423 /bookings/401/actions; 406 /bookings/401; 402 /bookings/401/ledger |
| Customers · first | 6511 | 6 | 58.3 | 25.8 | 10940 | 3988 | 4340 /customers?page_size=24&sort=-created_at&card_segment=attent; 2777 /customers?page_size=1&with_total=true; 2696 /customers/segments |
| Masters · first | 222 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 503 | 0 | 0.0 | 51.3 | 0 | 0 |  |
| A v3 report (collections) · first | 12919 | 2 | 421.5 | 79.2 | 2547 | 2349 | 6793 /reports/presets?report_key=collections; 4702 /reports/v3/collections?page_size=500 |
| Universal · first | 2910 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 8125 | 7 | 752.6 | 81.4 | 9178 | 6007 | 6839 /home/bundle?period=month; 4613 /bookings/agreement-desk/list; 716 /catalogues |
| Bookings · repeat | 2432 | 2 | 201.4 | 0.0 | 2198 | 1161 | 2161 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1202 /projects?page_size=100&with_total=false |
| A booking · repeat | 1232 | 3 | 2.5 | 0.0 | 2178 | 772 | 1101 /bookings/401/actions; 1076 /bookings/401; 1021 /bookings/401/ledger |
| Customers · repeat | 3264 | 4 | 4.9 | 0.0 | 8054 | 3075 | 3180 /customers?page_size=24&sort=-created_at&card_segment=attent; 2592 /customers/segments; 2121 /customers?page_size=1&with_total=true |
| Masters · repeat | 76 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 9041 | 2 | 1.3 | 0.0 | 1247 | 888 | 948 /auth/me; 498 /notifications/unread-count |
| A v3 report (collections) · repeat | 5884 | 2 | 421.4 | 0.0 | 1580 | 1176 | 5223 /reports/v3/collections?page_size=500; 5205 /reports/presets?report_key=collections |
| Universal · repeat | 10670 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 6928 | 8 | 758.4 | 0.0 | 905 | 392 | 4274 /bookings/agreement-desk/list; 1670 /home/bundle?period=month; 284 /universal/meta |
