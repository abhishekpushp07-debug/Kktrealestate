
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7956 | 2 | 1.8 | 1261.8 | 706 | 612 | 1911 /auth/login-options; 754 /health |
| Home (after sign-in) | 8441 | 15 | 165.3 | 30.2 | 11100 | 3397 | 3911 /home/bundle?period=month; 2411 /catalogues; 2064 /bootstrap |
| Bookings · first | 2989 | 2 | 33.2 | 105.0 | 2239 | 1163 | 1614 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1458 /projects?page_size=100&with_total=false |
| A booking · first | 7087 | 3 | 2.4 | 1198.0 | 398 | 172 | 298 /bookings/401/actions; 282 /bookings/401/ledger; 213 /bookings/401 |
| Customers · first | 5686 | 4 | 10.1 | 25.8 | 10217 | 4873 | 5174 /customers?page_size=24&sort=-created_at&card_segment=attent; 3172 /customers/segments; 2729 /customers?page_size=1&with_total=true |
| Masters · first | 885 | 1 | 2.5 | 5.5 | 632 | 632 | 882 /auth/me |
| Reports · first | 7522 | 3 | 1.7 | 51.3 | 6236 | 5765 | 5864 /reports/v3; 773 /notifications/unread-count; 159 /reports/v3 |
| A v3 report (collections) · first | 3689 | 1 | 115.8 | 79.2 | 2000 | 2000 | 3014 /reports/v3/collections?page_size=500 |
| Universal · first | 6219 | 1 | 0.7 | 0.0 | 887 | 887 | 5323 /reports/presets?report_key=collections |
| Home (again) · first | 9984 | 6 | 127.4 | 82.3 | 5958 | 3869 | 4391 /catalogues; 1772 /bookings/agreement-desk/list; 514 /notifications/unread-count |
| Bookings · repeat | 2720 | 2 | 33.2 | 0.0 | 3979 | 2001 | 2260 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2131 /projects?page_size=100&with_total=false |
| A booking · repeat | 957 | 3 | 2.4 | 0.0 | 738 | 295 | 806 /bookings/401/ledger; 800 /bookings/401; 766 /bookings/401/actions |
| Customers · repeat | 384 | 4 | 1.4 | 0.0 | 0 | 0 | 247 /customers?page_size=24&sort=-created_at&card_segment=attent; 239 /customers/segments; 231 /customers?page_size=1&with_total=true |
| Masters · repeat | 4852 | 4 | 10.1 | 0.0 | 10720 | 4118 | 4288 /customers?page_size=24&sort=-created_at&card_segment=attent; 2699 /customers/segments; 2319 /customers?page_size=1&with_total=true |
| Reports · repeat | 12119 | 3 | 3.5 | 0.0 | 2771 | 1937 | 2332 /auth/me; 1023 /notifications/unread-count; 185 /auth/me |
| A v3 report (collections) · repeat | 72 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 17904 | 6 | 410.2 | 0.0 | 5298 | 2157 | 4610 /reports/v3/collections?page_size=500; 4547 /reports/presets?report_key=collections; 3381 /universal/run |
| Home (again) · repeat | 1386 | 5 | 134.3 | 0.0 | 537 | 260 | 989 /bookings/agreement-desk/list; 590 /home/bundle?period=month; 192 /reports/presets |
