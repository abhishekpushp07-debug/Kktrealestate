
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4700 | 2 | 1.8 | 683.1 | 200 | 100 | 364 /auth/login-options; 281 /health |
| Home (after sign-in) | 9781 | 7 | 59.3 | 500.9 | 15170 | 6481 | 6712 /home/bundle?period=month; 3116 /catalogues; 2467 /bootstrap |
| Bookings · first | 4821 | 3 | 10.1 | 108.3 | 2111 | 1512 | 1581 /projects?page_size=100&with_total=false; 949 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 333 /projects?page_size=100&with_total=false |
| A booking · first | 7236 | 1 | 0.8 | 1204.1 | 385 | 385 | 433 /bookings/401/bundle |
| Customers · first | 5600 | 5 | 12.5 | 26.3 | 9323 | 4805 | 5112 /customers?page_size=24&sort=-created_at&card_segment=attent; 2688 /customers?page_size=1&with_total=true; 1503 /customers/segments |
| Masters · first | 451 | 1 | 0.7 | 5.5 | 154 | 154 | 184 /notifications/unread-count |
| Reports · first | 6116 | 1 | 0.8 | 52.0 | 5456 | 5456 | 5509 /reports/v3 |
| A v3 report (collections) · first | 2979 | 1 | 115.6 | 79.7 | 1653 | 1653 | 2290 /reports/v3/collections?page_size=500 |
| Universal · first | 6397 | 1 | 0.7 | 0.0 | 437 | 437 | 5279 /reports/presets?report_key=collections |
| Home (again) · first | 6806 | 4 | 23.7 | 0.0 | 4183 | 2173 | 2303 /bookings/agreement-desk/list?counts_only=true; 947 /catalogues; 885 /notifications/unread-count |
| Bookings · repeat | 1592 | 2 | 9.8 | 0.0 | 1723 | 876 | 1172 /projects?page_size=100&with_total=false; 1168 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 1597 | 1 | 0.8 | 0.0 | 1120 | 1120 | 1488 /bookings/401/bundle |
| Customers · repeat | 1292 | 4 | 9.3 | 0.0 | 2518 | 1125 | 1185 /customers?page_size=24&sort=-created_at&card_segment=attent; 1103 /customers/segments; 350 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3045 | 4 | 5.0 | 0.0 | 1733 | 1216 | 1229 /universal/hub-figures; 421 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 215 /reports/data-quality |
| A v3 report (collections) · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4394 | 2 | 116.3 | 0.0 | 48 | 40 | 3914 /reports/v3/collections?page_size=500; 3886 /reports/presets?report_key=collections |
| Home (again) · repeat | 6584 | 4 | 30.7 | 0.0 | 137 | 83 | 412 /notifications/unread-count; 322 /home/bundle?period=month; 194 /bookings/agreement-desk/list?counts_only=true |
