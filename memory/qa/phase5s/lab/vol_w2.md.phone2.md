
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 8118 | 2 | 1.8 | 1306.9 | 151 | 108 | 1341 /auth/login-options; 301 /health |
| Home (after sign-in) | 9931 | 12 | 973.9 | 30.2 | 8779 | 4377 | 6117 /bookings/agreement-desk/list; 5177 /catalogues; 2076 /home/bundle?period=month |
| Bookings · first | 2962 | 2 | 199.0 | 105.0 | 658 | 336 | 1414 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 531 /projects?page_size=100&with_total=false |
| A booking · first | 7406 | 3 | 2.4 | 1198.0 | 503 | 491 | 613 /bookings/401/ledger; 150 /bookings/401/actions; 128 /bookings/401 |
| Customers · first | 2041 | 4 | 49.7 | 25.8 | 2467 | 1352 | 1586 /customers?page_size=24&sort=-created_at&card_segment=attent; 1060 /customers/segments; 168 /customers?page_size=1&with_total=true |
| Masters · first | 261 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6613 | 3 | 9.8 | 51.3 | 6391 | 5948 | 5986 /universal/hub-figures; 312 /notifications/unread-count; 270 /auth/me |
| A v3 report (collections) · first | 4296 | 1 | 567.6 | 79.2 | 532 | 532 | 3584 /reports/v3/collections?page_size=500 |
| Universal · first | 15186 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 8294 | 7 | 890.4 | 81.4 | 10604 | 3136 | 7365 /bookings/agreement-desk/list; 2806 /catalogues; 2780 /home/bundle?period=month |
| Bookings · repeat | 1576 | 2 | 20.8 | 0.0 | 1011 | 606 | 798 /projects?page_size=100&with_total=false; 437 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 311 | 3 | 2.4 | 0.0 | 15 | 6 | 198 /bookings/401/actions; 192 /bookings/401/ledger; 158 /bookings/401 |
| Customers · repeat | 3793 | 4 | 4.9 | 0.0 | 8271 | 3610 | 3636 /customers?page_size=24&sort=-created_at&card_segment=attent; 2809 /customers/segments; 2217 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6803 | 2 | 2.0 | 0.0 | 4828 | 4819 | 4974 /universal/hub-figures; 214 /auth/me |
| A v3 report (collections) · repeat | 182 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 25412 | 7 | 578.6 | 0.0 | 2028 | 1488 | 7990 /reports/v3/collections?page_size=500; 6698 /notifications/unread-count; 6595 /reports/presets?report_key=collections |
| Home (again) · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
