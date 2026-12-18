
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4845 | 2 | 1.8 | 809.4 | 494 | 461 | 876 /health; 198 /auth/login-options |
| Home (after sign-in) | 9237 | 7 | 59.1 | 501.0 | 15169 | 4293 | 4831 /catalogues; 3643 /auth/login; 3186 /home/bundle?period=month |
| Bookings · first | 2303 | 2 | 9.8 | 108.3 | 1627 | 831 | 1221 /projects?page_size=100&with_total=false; 836 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 9238 | 1 | 0.8 | 1204.1 | 1327 | 1327 | 2355 /bookings/401/bundle |
| Customers · first | 5771 | 4 | 10.1 | 26.3 | 9987 | 4766 | 5337 /customers?page_size=24&sort=-created_at&card_segment=attent; 3294 /customers/segments; 2172 /customers?page_size=1&with_total=true |
| Masters · first | 2813 | 2 | 3.1 | 5.5 | 583 | 353 | 398 /notifications/unread-count; 396 /auth/me |
| Reports · first | 7584 | 1 | 1.3 | 52.0 | 6692 | 6692 | 7002 /universal/hub-figures |
| A v3 report (collections) · first | 2846 | 1 | 116.1 | 79.7 | 1405 | 1405 | 2171 /reports/v3/collections?page_size=500 |
| Universal · first | 5230 | 1 | 0.7 | 0.0 | 105 | 105 | 4423 /reports/presets?report_key=collections |
| Home (again) · first | 3972 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 4721 | 10 | 44.2 | 0.0 | 9009 | 2646 | 3033 /home/bundle?period=month; 2210 /bookings/agreement-desk/list?counts_only=true; 1949 /catalogues |
| A booking · repeat | 922 | 1 | 0.8 | 0.0 | 532 | 532 | 831 /bookings/401/bundle |
| Customers · repeat | 6574 | 4 | 4.0 | 0.0 | 15283 | 5791 | 6435 /customers?page_size=24&sort=-created_at&card_segment=attent; 4536 /customers/segments; 4283 /customers?page_size=1&with_total=true |
| Masters · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4658 | 1 | 1.3 | 0.0 | 4463 | 4463 | 4580 /universal/hub-figures |
| A v3 report (collections) · repeat | 63 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 21253 | 8 | 390.1 | 82.2 | 11326 | 6296 | 7829 /universal/run; 4620 /reports/v3/collections?page_size=500; 4519 /reports/presets?report_key=collections |
| Home (again) · repeat | 3829 | 2 | 29.4 | 0.0 | 3895 | 2759 | 3104 /home/bundle?period=month; 1242 /bookings/agreement-desk/list?counts_only=true |
