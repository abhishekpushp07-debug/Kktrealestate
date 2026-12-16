
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 8031 | 2 | 1.8 | 1261.9 | 699 | 602 | 1895 /auth/login-options; 833 /health |
| Home (after sign-in) | 8440 | 12 | 164.0 | 30.2 | 11179 | 3402 | 3976 /home/bundle?period=month; 2817 /bookings/agreement-desk/list; 2419 /catalogues |
| Bookings · first | 2988 | 2 | 33.2 | 105.0 | 2104 | 1165 | 1614 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1309 /projects?page_size=100&with_total=false |
| A booking · first | 7084 | 3 | 2.4 | 1198.0 | 463 | 176 | 298 /bookings/401/actions; 283 /bookings/401/ledger; 213 /bookings/401 |
| Customers · first | 5677 | 4 | 10.1 | 25.8 | 10158 | 4968 | 5180 /customers?page_size=24&sort=-created_at&card_segment=attent; 3182 /customers/segments; 2529 /customers?page_size=1&with_total=true |
| Masters · first | 2231 | 2 | 3.2 | 5.5 | 849 | 620 | 861 /auth/me; 344 /notifications/unread-count |
| Reports · first | 8502 | 2 | 2.1 | 51.3 | 12430 | 7894 | 7936 /universal/hub-figures; 4575 /reports/v3 |
| A v3 report (collections) · first | 3763 | 1 | 115.7 | 79.2 | 2247 | 2247 | 3072 /reports/v3/collections?page_size=500 |
| Universal · first | 6963 | 1 | 0.7 | 0.0 | 738 | 738 | 6044 /reports/presets?report_key=collections |
| Home (again) · first | 10880 | 6 | 127.4 | 82.3 | 7741 | 4063 | 5341 /catalogues; 2205 /bookings/agreement-desk/list; 1683 /reports/presets |
| Bookings · repeat | 2899 | 2 | 33.2 | 0.0 | 4280 | 2147 | 2406 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2209 /projects?page_size=100&with_total=false |
| A booking · repeat | 606 | 3 | 2.4 | 0.0 | 1007 | 353 | 512 /bookings/401/actions; 497 /bookings/401/ledger; 474 /bookings/401 |
| Customers · repeat | 10080 | 6 | 6.8 | 0.0 | 16298 | 7019 | 7094 /customers?page_size=24&sort=-created_at&card_segment=attent; 3896 /customers/segments; 3378 /customers?page_size=1&with_total=true |
| Masters · repeat | 34 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 276 | 1 | 0.3 | 0.0 | 0 | 0 | 161 /universal/hub-figures |
| A v3 report (collections) · repeat | 12278 | 3 | 117.1 | 0.0 | 9151 | 5210 | 8009 /reports/v3/collections?page_size=500; 4456 /reports/presets?report_key=collections; 1579 /notifications/unread-count |
| Universal · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 2542 | 1 | 0.6 | 0.0 | 13 | 13 | 1440 /auth/me |
