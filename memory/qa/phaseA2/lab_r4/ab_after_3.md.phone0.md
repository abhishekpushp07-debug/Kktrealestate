
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4906 | 2 | 1.8 | 809.5 | 1059 | 708 | 884 /health; 477 /auth/login-options |
| Home (after sign-in) | 6725 | 7 | 59.6 | 500.9 | 10188 | 3720 | 4008 /home/bundle?period=month; 3210 /catalogues; 1855 /auth/login |
| Bookings · first | 1063 | 2 | 0.7 | 102.0 | 0 | 0 | 176 /projects?page_size=100&with_total=false; 174 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7314 | 3 | 10.7 | 1204.1 | 5230 | 2613 | 3297 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 3099 /projects?page_size=100&with_total=false; 481 /bookings/401/bundle |
| Customers · first | 6899 | 4 | 10.1 | 26.3 | 13200 | 6091 | 6478 /customers?page_size=24&sort=-created_at&card_segment=attent; 3690 /customers/segments; 3206 /customers?page_size=1&with_total=true |
| Masters · first | 264 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4116 | 2 | 3.2 | 52.0 | 2606 | 1676 | 1816 /auth/me; 1085 /notifications/unread-count |
| A v3 report (collections) · first | 4205 | 1 | 115.9 | 79.7 | 2731 | 2731 | 3534 /reports/v3/collections?page_size=500 |
| Universal · first | 20161 | 6 | 6.4 | 88.5 | 7374 | 2710 | 4678 /reports/presets?report_key=collections; 3221 /universal/meta; 1788 /notifications/unread-count |
| Home (again) · first | 4630 | 2 | 29.8 | 0.0 | 5928 | 3609 | 4305 /home/bundle?period=month; 2755 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2979 | 2 | 6.9 | 0.0 | 4882 | 2490 | 2522 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2466 /projects?page_size=100&with_total=false |
| A booking · repeat | 640 | 1 | 0.8 | 0.0 | 210 | 210 | 508 /bookings/401/bundle |
| Customers · repeat | 7028 | 4 | 4.0 | 0.0 | 13099 | 6630 | 6916 /customers?page_size=24&sort=-created_at&card_segment=attent; 3535 /customers/segments; 3097 /customers?page_size=1&with_total=true |
| Masters · repeat | 2430 | 1 | 0.6 | 0.0 | 770 | 770 | 1006 /auth/me |
| Reports · repeat | 8045 | 2 | 2.0 | 0.0 | 9078 | 7865 | 7953 /universal/hub-figures; 1287 /notifications/unread-count |
| A v3 report (collections) · repeat | 42 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5229 | 2 | 0.7 | 0.0 | 0 | 0 | 4632 /reports/v3/collections?page_size=500; 4600 /reports/presets?report_key=collections |
| Home (again) · repeat | 11387 | 7 | 140.7 | 0.0 | 16179 | 7296 | 7531 /catalogues; 3510 /reports/v3/collections?page_size=500; 2568 /bookings/agreement-desk/list?counts_only=true |
