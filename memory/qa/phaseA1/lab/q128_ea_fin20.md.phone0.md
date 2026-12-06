
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4796 | 2 | 1.4 | 683.1 | 318 | 318 | 498 /health; 200 /auth/login-options |
| Home (after sign-in) | 6198 | 7 | 59.0 | 501.0 | 8200 | 2289 | 2762 /catalogues; 2696 /bootstrap; 1952 /home/bundle?period=month |
| Bookings · first | 3844 | 2 | 9.8 | 108.3 | 3654 | 1849 | 2488 /projects?page_size=100&with_total=false; 2481 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 6966 | 1 | 0.8 | 1204.1 | 92 | 92 | 167 /bookings/401/bundle |
| Customers · first | 5898 | 4 | 10.0 | 26.3 | 10940 | 5260 | 5452 /customers?page_size=24&sort=-created_at&card_segment=attent; 3211 /customers?page_size=1&with_total=true; 2477 /customers/segments |
| Masters · first | 282 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4264 | 2 | 3.2 | 52.0 | 2622 | 1819 | 2169 /auth/me; 940 /notifications/unread-count |
| A v3 report (collections) · first | 847 | 1 | 0.3 | 79.7 | 0 | 0 | 161 /reports/v3/collections?page_size=500 |
| Universal · first | 8298 | 5 | 409.1 | 82.2 | 9038 | 4062 | 6113 /universal/run; 2214 /catalogues; 2102 /reports/v3/collections?page_size=500 |
| Home (again) · first | 9190 | 3 | 30.3 | 0.0 | 8609 | 6881 | 7682 /home/bundle?period=month; 2043 /bookings/agreement-desk/list?counts_only=true; 308 /auth/me |
| Bookings · repeat | 2377 | 3 | 10.5 | 0.0 | 3577 | 1535 | 1991 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1892 /projects?page_size=100&with_total=false; 620 /notifications/unread-count |
| A booking · repeat | 1504 | 1 | 0.8 | 0.0 | 948 | 948 | 1393 /bookings/401/bundle |
| Customers · repeat | 3461 | 4 | 9.3 | 0.0 | 5696 | 3153 | 3372 /customers?page_size=24&sort=-created_at&card_segment=attent; 1322 /customers/segments; 1090 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 63 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 19269 | 8 | 408.4 | 0.0 | 1584 | 868 | 6882 /reports/v3/collections?page_size=500; 6113 /auth/me; 5496 /reports/presets?report_key=collections |
| Home (again) · repeat | 581 | 2 | 29.7 | 0.0 | 200 | 113 | 316 /home/bundle?period=month; 162 /bookings/agreement-desk/list?counts_only=true |
