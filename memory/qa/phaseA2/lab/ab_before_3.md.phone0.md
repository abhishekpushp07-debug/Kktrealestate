
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4832 | 2 | 1.8 | 809.4 | 859 | 433 | 684 /health; 542 /auth/login-options |
| Home (after sign-in) | 6269 | 7 | 59.3 | 500.7 | 12204 | 2850 | 3104 /home/bundle?period=month; 2918 /catalogues; 2868 /bootstrap |
| Bookings · first | 2480 | 2 | 9.9 | 108.3 | 2015 | 1018 | 1110 /projects?page_size=100&with_total=false; 1106 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7216 | 1 | 0.8 | 1204.1 | 43 | 43 | 424 /bookings/401/bundle |
| Customers · first | 5945 | 4 | 10.1 | 26.3 | 10517 | 4924 | 5452 /customers?page_size=24&sort=-created_at&card_segment=attent; 3331 /customers/segments; 2932 /customers?page_size=1&with_total=true |
| Masters · first | 291 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4705 | 2 | 3.1 | 52.0 | 1325 | 684 | 1010 /auth/me; 699 /notifications/unread-count |
| A v3 report (collections) · first | 2378 | 1 | 115.9 | 79.7 | 1045 | 1045 | 1761 /reports/v3/collections?page_size=500 |
| Universal · first | 8203 | 1 | 0.7 | 0.0 | 76 | 76 | 4938 /reports/presets?report_key=collections |
| Home (again) · first | 1771 | 3 | 1.0 | 82.2 | 0 | 0 | 211 /home/bundle?period=month; 201 /catalogues; 192 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 5567 | 6 | 61.9 | 0.0 | 7639 | 3999 | 4816 /home/bundle?period=month; 1811 /bookings/agreement-desk/list?counts_only=true; 1267 /projects?page_size=100&with_total=false |
| A booking · repeat | 1156 | 2 | 1.1 | 0.0 | 438 | 438 | 634 /bookings/401/bundle; 157 /notifications/unread-count |
| Customers · repeat | 6907 | 9 | 12.1 | 0.0 | 9160 | 4537 | 4631 /customers?page_size=24&sort=-created_at&card_segment=attent; 2066 /customers/segments; 1946 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8033 | 1 | 1.3 | 0.0 | 7865 | 7865 | 7964 /universal/hub-figures |
| A v3 report (collections) · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 22445 | 8 | 410.2 | 0.0 | 10437 | 3406 | 5561 /universal/run; 5021 /reports/v3/collections?page_size=500; 4172 /reports/presets?report_key=collections |
| Home (again) · repeat | 3705 | 2 | 30.0 | 0.0 | 4755 | 3095 | 3309 /home/bundle?period=month; 1691 /bookings/agreement-desk/list?counts_only=true |
