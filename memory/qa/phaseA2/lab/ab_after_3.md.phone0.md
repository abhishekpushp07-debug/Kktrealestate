
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4663 | 2 | 1.8 | 683.1 | 517 | 503 | 906 /health; 206 /auth/login-options |
| Home (after sign-in) | 8171 | 7 | 59.3 | 500.9 | 15492 | 4391 | 4674 /catalogues; 4591 /home/bundle?period=month; 2745 /bootstrap |
| Bookings · first | 4032 | 2 | 9.9 | 108.3 | 4159 | 2195 | 2627 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2342 /projects?page_size=100&with_total=false |
| A booking · first | 7891 | 1 | 0.8 | 1204.1 | 755 | 755 | 1136 /bookings/401/bundle |
| Customers · first | 929 | 4 | 1.4 | 26.3 | 0 | 0 | 469 /customers?page_size=24&sort=-created_at&card_segment=attent; 416 /customers/segments; 356 /customers?page_size=1&with_total=true |
| Masters · first | 2299 | 4 | 10.0 | 5.5 | 2139 | 1730 | 1806 /customers?page_size=24&sort=-created_at&card_segment=attent; 435 /customers/segments; 184 /customers?page_size=1&with_total=true |
| Reports · first | 4196 | 2 | 3.2 | 52.0 | 1838 | 1053 | 1209 /notifications/unread-count; 926 /auth/me |
| A v3 report (collections) · first | 3631 | 1 | 115.6 | 79.7 | 1812 | 1812 | 3002 /reports/v3/collections?page_size=500 |
| Universal · first | 5820 | 1 | 0.7 | 0.0 | 613 | 613 | 5201 /reports/presets?report_key=collections |
| Home (again) · first | 9703 | 4 | 52.1 | 82.2 | 10466 | 4473 | 4950 /home/bundle?period=month; 3892 /catalogues; 2183 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2118 | 3 | 7.5 | 0.0 | 3466 | 1512 | 1741 /projects?page_size=100&with_total=false; 1709 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 540 /notifications/unread-count |
| A booking · repeat | 1094 | 1 | 0.8 | 0.0 | 586 | 586 | 999 /bookings/401/bundle |
| Customers · repeat | 8112 | 4 | 9.3 | 0.0 | 17145 | 7311 | 8020 /customers?page_size=24&sort=-created_at&card_segment=attent; 5095 /customers/segments; 4509 /customers?page_size=1&with_total=true |
| Masters · repeat | 38 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7206 | 1 | 1.3 | 0.0 | 6959 | 6959 | 7152 /universal/hub-figures |
| A v3 report (collections) · repeat | 80 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 17556 | 6 | 142.4 | 0.0 | 2973 | 1276 | 5404 /reports/v3/collections?page_size=500; 4396 /reports/presets?report_key=collections; 1159 /catalogues |
| Home (again) · repeat | 3278 | 2 | 29.6 | 0.0 | 3792 | 2169 | 2415 /home/bundle?period=month; 1656 /bookings/agreement-desk/list?counts_only=true |
