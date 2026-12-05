
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4882 | 2 | 1.8 | 809.4 | 156 | 83 | 572 /health; 200 /auth/login-options |
| Home (after sign-in) | 9203 | 7 | 59.3 | 501.1 | 15785 | 4428 | 4972 /home/bundle?period=month; 3529 /auth/login; 3392 /catalogues |
| Bookings · first | 1316 | 2 | 0.7 | 102.0 | 0 | 0 | 462 /projects?page_size=100&with_total=false; 457 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7599 | 3 | 10.7 | 1204.1 | 2710 | 1252 | 1897 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1887 /projects?page_size=100&with_total=false; 702 /bookings/401/bundle |
| Customers · first | 6707 | 4 | 10.1 | 26.3 | 13237 | 5970 | 6284 /customers?page_size=24&sort=-created_at&card_segment=attent; 4083 /customers/segments; 2775 /customers?page_size=1&with_total=true |
| Masters · first | 217 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3907 | 2 | 3.1 | 52.0 | 1556 | 819 | 883 /notifications/unread-count; 829 /auth/me |
| A v3 report (collections) · first | 4096 | 1 | 115.8 | 79.7 | 2424 | 2424 | 3448 /reports/v3/collections?page_size=500 |
| Universal · first | 5977 | 1 | 0.7 | 0.0 | 1459 | 1459 | 5151 /reports/presets?report_key=collections |
| Home (again) · first | 9127 | 4 | 51.9 | 0.0 | 8012 | 3812 | 4091 /catalogues; 2958 /home/bundle?period=month; 1620 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 3562 | 3 | 10.5 | 6.3 | 5805 | 2601 | 2806 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2748 /projects?page_size=100&with_total=false; 1174 /notifications/unread-count |
| A booking · repeat | 409 | 1 | 0.8 | 0.0 | 255 | 255 | 317 /bookings/401/bundle |
| Customers · repeat | 1479 | 4 | 4.0 | 0.0 | 3236 | 1367 | 1385 /customers?page_size=24&sort=-created_at&card_segment=attent; 1249 /customers/segments; 604 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3694 | 3 | 4.4 | 0.0 | 6635 | 3293 | 3384 /reports/data-quality; 2022 /universal/hub-figures; 1585 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 43 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5105 | 2 | 116.3 | 0.0 | 878 | 750 | 4205 /reports/v3/collections?page_size=500; 4161 /reports/presets?report_key=collections |
| Home (again) · repeat | 13105 | 4 | 23.6 | 0.0 | 8156 | 4266 | 4626 /catalogues; 2723 /bookings/agreement-desk/list?counts_only=true; 1590 /notifications/unread-count |
