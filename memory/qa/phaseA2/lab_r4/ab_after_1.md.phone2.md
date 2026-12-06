
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4784 | 2 | 1.8 | 809.4 | 508 | 433 | 815 /health; 210 /auth/login-options |
| Home (after sign-in) | 8283 | 7 | 59.1 | 501.0 | 12560 | 4134 | 4610 /catalogues; 2882 /auth/login; 2568 /home/bundle?period=month |
| Bookings · first | 5359 | 2 | 9.8 | 108.3 | 5982 | 3063 | 3885 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 3801 /projects?page_size=100&with_total=false |
| A booking · first | 7487 | 1 | 0.8 | 1204.1 | 306 | 306 | 599 /bookings/401/bundle |
| Customers · first | 8677 | 8 | 13.9 | 26.3 | 19286 | 6948 | 7794 /customers?page_size=24&sort=-created_at&card_segment=attent; 5322 /customers/segments; 4895 /customers?page_size=1&with_total=true |
| Masters · first | 223 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6433 | 1 | 1.3 | 52.0 | 5658 | 5658 | 5850 /universal/hub-figures |
| A v3 report (collections) · first | 3297 | 1 | 115.9 | 79.7 | 2015 | 2015 | 2668 /reports/v3/collections?page_size=500 |
| Universal · first | 5420 | 1 | 0.7 | 0.0 | 83 | 83 | 4728 /reports/presets?report_key=collections |
| Home (again) · first | 2725 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 3687 | 4 | 23.7 | 0.0 | 4762 | 2790 | 3268 /catalogues; 1566 /bookings/agreement-desk/list?counts_only=true; 541 /notifications/unread-count |
| A booking · repeat | 719 | 1 | 0.8 | 0.0 | 472 | 472 | 622 /bookings/401/bundle |
| Customers · repeat | 7400 | 4 | 9.3 | 0.0 | 16751 | 6739 | 7308 /customers?page_size=24&sort=-created_at&card_segment=attent; 5321 /customers/segments; 4457 /customers?page_size=1&with_total=true |
| Masters · repeat | 65 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 10266 | 3 | 3.5 | 0.0 | 2105 | 1172 | 1473 /notifications/unread-count; 1183 /auth/me; 162 /auth/me |
| A v3 report (collections) · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6816 | 2 | 116.6 | 0.0 | 1759 | 1302 | 5733 /reports/v3/collections?page_size=500; 4825 /reports/presets?report_key=collections |
| Home (again) · repeat | 7096 | 4 | 51.8 | 82.2 | 6435 | 3733 | 4377 /home/bundle?period=month; 1283 /catalogues; 1209 /bookings/agreement-desk/list?counts_only=true |
